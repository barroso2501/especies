# modelo_riqueza.R
# Ajusta o modelo de riqueza por hexágono decidido na D10 (30/12/2026): esforço dentro do modelo; versão com domínios
# principal e versão sem domínios ao lado; com e sem nativa; com e sem termo espacial; sensibilidades e validação em blocos.
# Uso: Rscript modelo_riqueza.R <dados_modelo.csv> <pasta de saída>     Requer: mgcv, parallel
suppressMessages({library(mgcv); library(parallel)})
a <- commandArgs(TRUE); D <- read.csv(a[1]); saida <- a[2]; set.seed(20261230)
D$dom <- factor(D$cd_dominio); D$lev <- log(D$eventos); D$la <- log(pmax(D$terrestre_ha, 1)/40000)
GRANDES <- c("Amazônia", "Caatinga", "Cerrado", "Mata Atlântica"); PEQUENOS <- c("Pampa", "Pantanal")
LINEAR <- c("sec","fogo","sec_F","sec_S","sec_C","fogo_F","fogo_S","fogo_C")

# Alcance do termo espacial (km), escolhido só com o esforço, por AIC, sem olhar nativa, fogo ou secundária
fml <- function(vars, dom, esp, alc, esforco=TRUE, n=1000) {
  t <- c("la", if (esforco) "s(lev,k=6)", sapply(vars, function(v) if (v %in% LINEAR) v else sprintf("s(%s,k=5)", v)),
         if (dom) "s(dom,bs='re')", if (esp) sprintf("s(x,y,bs='gp',k=%d,m=c(-2,%d))", min(200, as.integer(n/3)), alc))   # menos funções de base nos recortes pequenos
  as.formula(paste("S ~", paste(unlist(t), collapse=" + "))) }
ajusta <- function(f, d) bam(f, data=d, family=Gamma(log), method="fREML", discrete=TRUE, drop.unused.levels=FALSE)

# Efeito de uma variável: razão entre a riqueza prevista no percentil 75 e no 25 da variável, com o resto igual.
# Erro-padrão: o maior entre o do modelo e o robusto por bloco de 5 x 5 hexágonos.
efeito <- function(m, d, v, lim) {
  n <- d[rep(1, 2), ]; n[[v]] <- lim; X <- predict(m, n, type="lpmatrix"); w <- X[2, ]-X[1, ]
  mu <- fitted(m); E <- rowsum(model.matrix(m)*(d$S-mu)/mu/m$sig2, d$bloco); V <- m$Vp %*% crossprod(E) %*% m$Vp
  est <- sum(w*coef(m)); ep <- sqrt(max(w %*% m$Vp %*% w, w %*% V %*% w))
  c(razao=exp(est), inf=exp(est-1.96*ep), sup=exp(est+1.96*ep), p=2*pnorm(-abs(est/ep))) }
moran <- function(d, z) { k <- paste(d$q, d$r); z <- z-mean(z); s <- n <- 0      # vizinhos imediatos
  for (v in list(c(1,0), c(0,1), c(1,-1))) { j <- match(paste(d$q+v[1], d$r+v[2]), k); o <- !is.na(j); s <- s+sum(z[o]*z[j[o]]); n <- n+sum(o) }
  s/n/mean(z^2) }
desvio <- function(y, mu) 2*((y-mu)/mu-log(y/mu))                                # desvio da distribuição Gama

# Previsão nos blocos deixados de fora: ganho em relação ao modelo só com o esforço (positivo = melhora)
valida <- function(d, f, f0) {
  b <- sort(unique(d$bloco)); set.seed(1); dobra <- setNames(sample(rep(1:10, length.out=length(b))), b)[d$bloco]
  g <- numeric(nrow(d)); base <- g
  for (k in 1:10) { tr <- d[dobra != k, ]; te <- d[dobra == k, ]
    g[dobra == k] <- desvio(te$S, predict(ajusta(f0, tr), te, type="response"))-desvio(te$S, predict(ajusta(f, tr), te, type="response"))
    base[dobra == k] <- desvio(te$S, predict(ajusta(f0, tr), te, type="response")) }
  s <- rowsum(g, d$bloco)[, 1]; c(ganho_pct=100*sum(g)/sum(base), z=sum(g)/sqrt(sum((s-mean(s))^2))) }

um_bioma <- function(b, dom, esp, parte) {
  B <- D[D$bioma == b, ]; sai <- list(); val <- list(); curva <- list()
  pega <- function(conj, filtro=TRUE, vars=c("nativa_pct","sec","fogo")) { d <- B[B$conjunto == conj, ]; d <- d[eval(substitute(filtro), d, parent.frame()), ]
    d <- d[complete.cases(d[, unique(c("S","lev", vars))]), ]; d$dom <- factor(d$dom); d }
  P <- pega("s70"); lim <- lapply(setNames(nm=c("nativa_pct","nativa_1985",LINEAR)), function(v) quantile(B[B$conjunto=="s70", v], c(.25,.75), na.rm=TRUE))
  alc <- c(30, 60); alc <- alc[which.min(sapply(alc, function(x) AIC(ajusta(fml(NULL, TRUE, TRUE, x, n=nrow(P)), P))))]
  roda <- function(d, vars, nome, dom, esp, esforco=TRUE) { m <- ajusta(fml(vars, dom, esp, alc, esforco, nrow(d)), d); mo <- moran(d, residuals(m))
    for (v in vars) sai[[length(sai)+1]] <<- data.frame(bioma=b, versao=nome, modelo=paste(vars, collapse="+"), dominios=dom, espacial=esp, variavel=v, n=nrow(d),
      p25=lim[[v]][[1]], p75=lim[[v]][[2]], t(efeito(m, d, v, unname(lim[[v]]))), moran1=mo, alcance_km=alc, desvio_explicado=summary(m, re.test=FALSE)$dev.expl)
    m }
  N <- "nativa_pct"
  {
    if (parte != "sens") for (vs in list(N, "sec", "fogo", c("sec","fogo"), c(N,"sec"), c(N,"fogo"), c(N,"sec","fogo"))) {
      if (parte == "principal") m <- roda(P, vs, "principal", dom, esp)
      if (parte == "principal" && identical(vs, N)) { g <- P[rep(1, 50), ]; g[[N]] <- seq(quantile(P[[N]], .02), quantile(P[[N]], .98), length.out=50); X <- predict(m, g, type="lpmatrix"); r <- P[1, ]; r[[N]] <- median(P[[N]]); W <- sweep(X, 2, predict(m, r, type="lpmatrix")[1, ])
        e <- W %*% coef(m); s <- sqrt(rowSums((W %*% m$Vp)*W)); curva[[length(curva)+1]] <- data.frame(bioma=b, dominios=dom, espacial=esp, nativa=g[[N]], razao=exp(e), inf=exp(e-1.96*s), sup=exp(e+1.96*s)) }
      if (parte == "valida") if (length(vs) != 2 || identical(vs, c("sec","fogo"))) val[[length(val)+1]] <- data.frame(bioma=b, dominios=dom, espacial=esp, modelo=paste(vs, collapse="+"), t(valida(P, fml(vs, dom, esp, alc, n=.9*nrow(P)), fml(NULL, dom, esp, alc, n=.9*nrow(P))))) }
    if (parte == "sens") {
    # sensibilidades: a mesma pergunta com outro recorte dos dados
    S <- list("sem esforço no modelo"=NULL, "500 eventos ou mais"=pega("s70", eventos >= 500), "só rarefeitos"=pega("s70", modo == "rarefeito"), "cobertura 0,6"=pega("s60"), "cobertura 0,8"=pega("s80"),
              "sem hexágonos parciais"=pega("s70", frac_brasil >= .9), "sem espécie com 20% ou mais"=pega("s70", dominante < .2), "riqueza observada, sem corte"=pega("observada"))
    for (s in names(S)) for (vs in list(N, "sec", "fogo", c(N,"sec","fogo"))) roda(if (is.null(S[[s]])) P else S[[s]], vs, s, dom, esp, !is.null(S[[s]]))
    roda(pega("s70_1985", vars="nativa_1985"), "nativa_1985", "eventos desde 1985 e nativa de 1985", dom, esp)
    for (g in c("F","S","C")) { v <- paste0(c("sec_","fogo_"), g); d <- pega("s70", vars=c(N, v)); if (nrow(d) >= 100) { roda(d, v, paste("grupo", g), dom, esp); roda(d, c(N, v), paste("grupo", g), dom, esp) } } } }
  list(ef=do.call(rbind, sai), val=do.call(rbind, val), curva=do.call(rbind, curva)) }

pequeno <- function(b) { sai <- list()                                            # Pampa e Pantanal: só esforço e nativa, em reta
  for (conj in c("s70","s60","observada")) for (dom in c(FALSE, TRUE)) { d <- D[D$bioma == b & D$conjunto == conj, ]; d$dom <- factor(d$dom)
    m <- gam(if (dom) S ~ lev+nativa_pct+dom else S ~ lev+nativa_pct, data=d, family=Gamma(log)); L <- unname(quantile(D$nativa_pct[D$bioma==b & D$conjunto=="s70"], c(.25,.75)))
    sai[[length(sai)+1]] <- data.frame(bioma=b, versao=conj, modelo="nativa_pct", dominios=dom, espacial=FALSE, variavel="nativa_pct", n=nrow(d), p25=L[1], p75=L[2], t(efeito(m, d, "nativa_pct", L)), moran1=moran(d, residuals(m)), alcance_km=NA, desvio_explicado=summary(m)$dev.expl) }
  do.call(rbind, sai) }

# 48 partes independentes, distribuídas em 4 processos
G <- expand.grid(parte=c("sens","valida","principal"), dom=c(TRUE,FALSE), esp=c(TRUE,FALSE), b=GRANDES, stringsAsFactors=FALSE); G <- G[order(!G$esp, G$parte == "principal"), ]
R <- mclapply(seq_len(nrow(G)), function(i) { t0 <- Sys.time(); r <- um_bioma(G$b[i], G$dom[i], G$esp[i], G$parte[i]); message(paste(G[i, ], collapse=" "), " ", round(difftime(Sys.time(), t0, units="secs")), " s"); r }, mc.cores=4, mc.preschedule=FALSE); ruim <- sapply(R, inherits, "try-error"); if (any(ruim)) stop(R[ruim][[1]])
ef <- rbind(do.call(rbind, lapply(R, `[[`, "ef")), do.call(rbind, lapply(PEQUENOS, pequeno)))
grava <- function(x, n) { i <- sapply(x, is.numeric); x[i] <- lapply(x[i], signif, 5); write.csv(x, file.path(saida, n), row.names=FALSE) }
grava(ef, "modelo_efeitos.csv"); grava(do.call(rbind, lapply(R, `[[`, "val")), "modelo_validacao_blocos.csv"); grava(do.call(rbind, lapply(R, `[[`, "curva")), "modelo_curva_nativa.csv")
writeLines(c(R.version.string, paste("mgcv", packageVersion("mgcv")), "semente 20261230", paste("dados md5", tools::md5sum(a[1]))), file.path(saida, "modelo_proveniencia.txt"))
