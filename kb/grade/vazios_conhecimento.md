---
titulo: Vazios de conhecimento sobre plantas nativas por ambiente e conversão até 2024
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md
scripts: vazios/scripts/vazios_por_ambiente.py, estabilidade_dominios.py, figuras_vazios.py (arquivos do projeto)
dados: vazios/dados/ nos arquivos do projeto
gerado_em: 2026-12-30
status: exploratório, descritivo; "sem registro" = zero (D13) e "perdido" = 30% ou menos restantes (D14) DECIDIDOS; demais limites PROPOSTOS
---

# Vazios de conhecimento por ambiente

Texto completo, mapas e tabelas: https://claude.ai/artifact/DVamtsKjEFFENkGheqaK6x

## Definições (propostas)
- Vazio = zero evento de nativa em análise; ou 1 a 19; ou 20 ou mais no total, mas menos de 20 desde 2000. Base _6, 21.852 hexágonos com terra.
- Convertido = área terrestre não nativa (Coleção 11, 2024). Ambiente = domínio natural do IBGE.

## Resultado
- 15.280 hexágonos vazios, 70,1% da terra; 28,1% dela convertida (45,1% fora dos vazios; a diferença vem da Amazônia).
- Sete domínios com metade ou mais em vazio e metade ou mais do vazio convertido; dois (Planaltos Meridionais do Cerrado, Semidecidual do Oeste Meridional) reúnem 49% dos 1.395 vazios com menos de 20% de nativa.

## Teste crítico
- A parte vazia vai de 56% a 86% conforme os limites; a ordem dos domínios não muda (Spearman de 0,98 ou mais).
- Só 1 dos 7 domínios cumpre o critério nos 9 pares de limites; Planaltos do Brasil Central, em 5.
- Com 36 classes de clima e relevo a região se mantém, mas só cerca de metade dos hexágonos coincide.
- Muito convertido não é menos conhecido: 61% dos hexágonos com menos de 20% de nativa são vazios, contra 70% do país.
- Vazio é de informação; não vazio não quer dizer conhecido (3.971 têm cobertura abaixo de 0,7).

## Janela 1985–2025: oito classes (Mario, 30/12/2026)

É a pergunta principal; substitui a leitura por "20 eventos desde 2000". **Decidido pelo Mario:** as classes e a redação, "sem registro" = zero evento (D13) e "perdido" = 30% ou menos de nativa em 2024 (D14). **Propostos, sem decisão:** 50% de nativa para potencial, cobertura de 0,7 só com 2000–2025, queda de 10% desde 2000 na classe 8. Fim em 2024 na cobertura (2025 testado). Script: `vazios/scripts/coleta_e_perda_1985_2025.py`; texto na primeira aba do documento.

| Classe | Hexágonos (zero evento) | Até 4 eventos (sensibilidade) | Versão anterior, perda relativa (zero) |
|---|---|---|---|
| 1 Convertido sem registro | 730 | 1.348 | 426 |
| 2 Conhecimento anterior a 1985 | 9.464 | 4.517 | 9.464 |
| 3 Perdido sem registro | 285 | 786 | 1.024 |
| 4 Primeiros registros em 1985–1999 | 2.963 | 2.360 | 2.963 |
| 5 Bem amostrado desde 2000 | 2.159 | 2.159 | 2.159 |
| 6 Vazio com potencial de coleta | 4.374 | 7.221 | 4.091 |
| 7 Registrado antes da perda | 1.153 | 557 | 3.128 |
| 8 Vazio em conversão | 1.078 | 2.308 | 1.215 |
| À parte: perda de 30% ou mais, sem coleta, ainda acima de 30% | 722 | 1.543 | – |

As classes podem se sobrepor (3 e 8 não); 3.864 hexágonos não caem em nenhuma das oito. O perfil só separa a perda antes e depois de 2000. Teste crítico: D13 e D14 em `kb/especies_ameacadas.md`.
