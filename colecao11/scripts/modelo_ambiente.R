# modelo_ambiente.R
# Testa se a associação entre nativa e riqueza resiste ao controle de relevo e clima, seguindo plano_relevo_clima.md
# (variáveis e critério fixados antes dos dados). Reaproveita as funções de modelo_riqueza.R, sem mudar o modelo.
# Uso: Rscript modelo_ambiente.R <dados_modelo.csv> <ambiente_hexagonos_limpo.csv> <modelo_riqueza.R> <pasta de saída>
suppressMessages({library(mgcv); library(parallel)})
a <- commandArgs(TRUE); D <- read.csv(a[1]); A <- read.csv(a[2]); saida <- a[4]
# lê do script original só as funções, para garantir que a conta é a mesma
L <- readLines(a[3]); i1 <- grep("^GRANDES <-", L); i2 <- grep("^um_bioma <-", L); eval(parse(text=L[i1:(i2-1)]))
D <- merge(D, A[, c("hex_id","ambiente_ok","declividade_media","altitude_media","prec_anual","deficit_anual","temp_media","prec_sazonalidade","altitude_desvio","areia_pct")], by="hex_id")
D <- D[D$ambiente_ok %in% c("True","TRUE",TRUE) & complete.cases(D[, c("nativa_pct","sec","fogo","declividade_media","altitude_media","prec_anual","deficit_anual")]), ]
D$dom <- factor(D$cd_dominio); D$lev <- log(D$eventos); D$la <- log(pmax(D$terrestre_ha, 1)/40000)
N <- "nativa_pct"; AMB <- c("declividade_media","altitude_media","prec_anual","deficit_anual")   # as quatro principais, iguais em todos os biomas
CTRL <- list("sem relevo e clima"=character(), "com relevo e clima"=AMB, "só relevo"=AMB[1:2], "só clima"=AMB[3:4], "mais sazonalidade"=c(AMB,"prec_sazonalidade"),
  "temperatura no lugar da altitude"=c("declividade_media","temp_media","prec_anual","deficit_anual"), "desvio da altitude no lugar da declividade"=c("altitude_desvio","altitude_media","prec_anual","deficit_anual"), "mais areia"=c(AMB,"areia_pct"))
f <- function(nat, ctrl, dom, esp, alc, n, esforco=TRUE) { g <- fml(if (nat) N, dom, esp, alc, esforco, n)          # curvas do ambiente: até 3 graus de liberdade
  if (length(ctrl)) update(g, paste(". ~ . +", paste(sprintf("s(%s,k=4)", ctrl), collapse=" + "))) else g }
LIM <- lapply(split(D[D$conjunto=="s70", N], D$bioma[D$conjunto=="s70"]), function(v) unname(quantile(v, c(.25,.75))))
um <- function(b, dom, esp, parte) { alc <- if (b == "Amazônia") 30 else 60                                         # alcances já escolhidos no modelo original
  P <- D[D$bioma==b & D$conjunto=="s70", ]; P$dom <- factor(P$dom)
  if (parte == "valida") return(data.frame(bioma=b, dominios=dom, espacial=esp, t(valida(P, f(TRUE,AMB,dom,esp,alc,.9*nrow(P)), f(FALSE,AMB,dom,esp,alc,.9*nrow(P))))))
  r <- list(); roda <- function(d, c0, rec, esf=TRUE) { d$dom <- factor(d$dom); d <- d[complete.cases(d[, c(N, CTRL[[c0]])]), ]; m <- ajusta(f(TRUE, CTRL[[c0]], dom, esp, alc, nrow(d), esf), d)
    r[[length(r)+1]] <<- data.frame(bioma=b, recorte=rec, controle=c0, dominios=dom, espacial=esp, n=nrow(d), t(efeito(m, d, N, LIM[[b]])), moran1=moran(d, residuals(m)), desvio_explicado=summary(m, re.test=FALSE)$dev.expl) }
  for (c0 in names(CTRL)) roda(P, c0, "todos")
  for (c0 in names(CTRL)[1:2]) { roda(P[P$eventos >= 500, ], c0, "500 eventos ou mais"); roda(P[P$modo == "rarefeito", ], c0, "só rarefeitos"); roda(P[P$dominante < .2, ], c0, "sem espécie com 20% ou mais")
    roda(P, c0, "sem esforço no modelo", FALSE); roda(D[D$bioma==b & D$conjunto=="observada", ], c0, "riqueza observada, sem corte") }
  do.call(rbind, r) }
# quanto da nativa relevo e clima explicam (não envolve a riqueza)
col <- do.call(rbind, lapply(GRANDES, function(b) { P <- D[D$bioma==b & D$conjunto=="s70", ]; P$dom <- factor(P$dom); s <- paste(sprintf("s(%s,k=4)", AMB), collapse="+")
  r2 <- function(x) summary(gam(as.formula(paste("nativa_pct ~", x)), data=P, method="REML"), re.test=FALSE)$r.sq
  data.frame(bioma=b, n=nrow(P), r2_ambiente=r2(s), r2_dominio=r2("s(dom,bs='re')"), r2_ambos=r2(paste(s, "+ s(dom,bs='re')"))) }))
G <- expand.grid(parte=c("efeito","valida"), dom=c(TRUE,FALSE), esp=c(TRUE,FALSE), b=GRANDES, stringsAsFactors=FALSE); G <- G[order(!G$esp), ]
R <- mclapply(seq_len(nrow(G)), function(i) um(G$b[i], G$dom[i], G$esp[i], G$parte[i]), mc.cores=4, mc.preschedule=FALSE); ruim <- sapply(R, inherits, "try-error"); if (any(ruim)) stop(R[ruim][[1]])
grava <- function(x, n) { i <- sapply(x, is.numeric); x[i] <- lapply(x[i], signif, 5); write.csv(x, file.path(saida, n), row.names=FALSE) }
grava(do.call(rbind, R[G$parte=="efeito"]), "ambiente_efeitos.csv"); grava(do.call(rbind, R[G$parte=="valida"]), "ambiente_validacao_blocos.csv"); grava(col, "ambiente_colinearidade.csv")
writeLines(c(R.version.string, paste("mgcv", packageVersion("mgcv")), paste(basename(a[1:3]), tools::md5sum(a[1:3]))), file.path(saida, "ambiente_proveniencia.txt"))
