"""
riqueza_cobertura.py
Riqueza padronizada a uma cobertura amostral (Chao & Jost 2012; Chao et al. 2014) e seu erro por reamostragem.
Usado por diagnostico_forma_modelo.py e teste_esforco_riqueza.py. Não roda sozinho.
"""
import numpy as np
from scipy.special import gammaln
ALVO = 0.7                                               # cobertura-alvo da D10

def riqueza(f):
    """f: eventos por espécie. Devolve riqueza na cobertura-alvo, tamanho de amostra necessário e cobertura a 2n."""
    f = f[f > 0]; n = f.sum(); x, k = np.unique(f, return_counts=True)
    f1, f2 = (f == 1).sum(), (f == 2).sum()
    A = (n-1)*f1/((n-1)*f1+2*f2) if f2 > 0 else ((n-1)*(f1-1)/((n-1)*(f1-1)+2) if f1 > 1 else 0.)
    c0, c2 = 1-f1/n*A, 1-f1/n*A**(n+1)
    if c0 >= ALVO:                                       # rarefação: procura m com cobertura esperada = alvo
        def comb(m, y, N):                                # C(N-y, m)/C(N, m); vale 0 quando m > N-y
            ok = N-y-m > -1e-9
            r = np.zeros(len(y)); z = np.maximum(N-y[ok]-m, 0)
            r[ok] = np.exp(gammaln(N-y[ok]+1)-gammaln(z+1)-gammaln(N+1)+gammaln(N-m+1)); return r
        cob = lambda m: 1-(k*x/n*comb(m, x-1, n-1)).sum()
        a, b = 1., n-1.
        for _ in range(45):
            meio = (a+b)/2
            a, b = (meio, b) if cob(meio) < ALVO else (a, meio)
        return (k*(1-comb(b, x, n))).sum(), b, c2
    if A <= 0 or A >= 1: return np.nan, np.nan, c2        # não dá para extrapolar
    extra = np.log(n/f1*(1-ALVO))/np.log(A)-1             # eventos a mais para chegar ao alvo
    f0 = (n-1)/n*(f1*f1/(2*f2) if f2 > 0 else f1*(f1-1)/2)
    return len(f)+f0*(1-(1-f1/(n*f0+f1))**extra), n+extra, c2

def erro(f, rng, REPET=100):
    """Erro relativo (desvio do log) por reamostragem de uma comunidade estimada, com as espécies não vistas."""
    n = f.sum(); f1, f2 = (f == 1).sum(), (f == 2).sum()
    A = (n-1)*f1/((n-1)*f1+2*f2) if f2 > 0 else ((n-1)*(f1-1)/((n-1)*(f1-1)+2) if f1 > 1 else 0.)
    falta = f1/n*A; f0 = int(np.ceil((n-1)/n*(f1*f1/(2*f2) if f2 > 0 else f1*(f1-1)/2)))
    p = f/n; w = falta/max((p*(1-p)**n).sum(), 1e-12); p = p*(1-w*(1-p)**n)   # desconta das vistas a fração que falta
    if f0 > 0: p = np.r_[p, np.full(f0, falta/f0)]
    v = np.array([riqueza(a)[0] for a in rng.multinomial(n, p/p.sum(), REPET)])
    v = v[np.isfinite(v) & (v > 0)]
    return np.log(v).std(ddof=1) if len(v) > REPET*.8 else np.nan

