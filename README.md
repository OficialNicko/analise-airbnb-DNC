# Desafio Escola DNC — Análise de anúncios do Airbnb no Rio

Projeto de portfólio em construção para explorar como preços anunciados se relacionam com tipo de acomodação, capacidade e bairro.

## Perguntas

- Como variam os preços medianos entre tipos de acomodação?
- Quais bairros têm preços medianos mais altos entre os que possuem amostra suficiente?
- Quanto as observações marcadas pelo limite IQR alteram as comparações?

## Método

O script combina anúncios e avaliações por `id` com validação de relação um para um, confere colunas essenciais, converte campos numéricos e remove apenas preços ausentes ou não positivos. Valores extremos não são excluídos da análise principal: são marcados pelo limite superior IQR e os resultados de preço por tipo são comparados com e sem eles. O boxplot limita a escala apenas para visualização e informa isso.

## Dados necessários

Coloque `listings_cleaned.csv` e `reviews.csv` em `data/`. Ambos devem conter `id`. O script também usa `price`, `neighbourhood_cleansed`, `room_type` e `accommodates`; demais campos numéricos são opcionais. A pasta `data/` não acompanha este rascunho. Confirme a fonte, licença, moeda e período dos arquivos antes de redistribuir dados ou publicar conclusões.

## Executar

Requer Python 3.10+ e `pandas`, `numpy` e `matplotlib`.

```bash
python -m pip install pandas numpy matplotlib
python analysis.py
```

Os arquivos gerados aparecem em `outputs/`: resumo de qualidade, medianas por tipo e bairro e o gráfico `price_by_room_type.png`.

## Interpretação e limites

Preço anunciado não é necessariamente preço efetivamente pago, receita ou lucro. Diferenças entre bairros não demonstram causalidade e podem refletir sazonalidade, datas, tamanho da amostra ou composição dos anúncios. A regra IQR é uma sinalização estatística, não um critério automático para apagar observações. O corte mínimo de dez anúncios por bairro serve apenas para evitar destacar grupos muito pequenos e deve ser revisto com a distribuição real.

## Créditos e status

Código e documentação reescritos para portfólio a partir de aprendizado em análise de dados. Nenhum material didático do curso foi copiado. Rascunho: falta validar a fonte/licença e executar a análise com os dados autorizados antes de publicar resultados.


## Prévia do dashboard

![Prévia do dashboard — dados fictícios](dashboard_preview.svg)

[Abrir dashboard demonstrativo](dashboard_preview.html). Os valores mostrados são ilustrativos; os resultados reais dependem da validação dos dados e da fonte.


