# Cadastro territorial demonstrativo — Joel Feitosa

Projeto técnico de portfólio voltado à estruturação, coleta e validação de dados cadastrais com QGIS, QField e Python. A base representa um município hipotético, sem reproduzir dados de clientes, cadastros oficiais ou imóveis reais.

Este projeto foi estruturado e revisado como demonstração técnica. O pacote completo contém o QGZ, o GeoPackage, dois mapas, um script de auditoria e seu relatório de validação.

## Estrutura da base

Todos os dados estão no GeoPackage `cadastro_ficticio.gpkg`, em SIRGAS 2000 / UTM zona 22S (EPSG:31982).

| Camada | Geometria | Registros |
| --- | --- | ---: |
| Distritos | Multipolígono | 2 |
| Setores | Multipolígono | 4 |
| Quadras | Multipolígono | 45 |
| Lotes | Multipolígono | 463 |
| Edificações | Multipolígono | 409 |
| Unidades imobiliárias | Ponto | 770 |
| Controle de campo | Multipolígono | 463 |

### Modelo relacional

- Distrito → setores → quadras → lotes.
- Lote → edificações e unidades.
- Edificação → unidades.
- Lote → controle de campo (um registro por lote).

As relações usam UUIDs. A inscrição imobiliária segue a estrutura demonstrativa DD.SS.QQQ.LLLL.UUU. As 121 unidades territoriais de lotes baldios e de área pública não possuem edificação vinculada, por definição do modelo.

## Como abrir o pacote completo

1. Extraia o projeto completo para uma pasta.
2. Abra `cadastro_ficticio.qgz` no QGIS. A versão foi verificada no QGIS 3.40.6; recomenda-se 3.40 ou superior.
3. Mantenha o GeoPackage ao lado do QGZ e preserve a estrutura de pastas.
4. Ative a camada **Unidades** para conferir os pontos e **Controle de campo** para verificar as situações de coleta.
5. Use a ferramenta Identificar para abrir os formulários em abas. As relações estão incorporadas nos formulários de lotes, edificações e demais níveis.

## Demonstração de coleta

A camada Controle de campo contém dados simulados, com situação da coleta, número de visitas, data, equipe, observações e um campo opcional para foto. Os status têm representação visual distinta:

- Pendente
- Visita realizada
- Revisar
- Finalizado

O mapa demonstrativo de acompanhamento integra a pasta `Imagens` do pacote.

O formulário inclui listas de domínio, valores padrão e restrições. Para experimentar em campo, copie a pasta completa para o dispositivo, abra uma cópia do QGZ no QField (ou prepare-a com QFieldSync) e teste a edição, o relacionamento e o local de armazenamento das fotografias. A compatibilidade móvel e a sincronização não foram executadas nesta revisão; verifique-as antes de usar qualquer fluxo em produção. Não use GPS para coletar informações de imóveis reais sobre a geometria demonstrativa.

## Controle de qualidade

O script `Scripts/validar_cadastro.py` utiliza apenas Python e SQLite e abre o GeoPackage em modo de leitura.

```bash
python Scripts/validar_cadastro.py
```

A auditoria verifica integridade do banco, UUIDs, vínculos inválidos, inconsistências entre unidades e edificações, e registros de controle de campo. A saída inicial está em `Scripts/resultado_validacao.json`. Foram verificadas também, no QGIS, as geometrias e sobreposições, sem inconsistências detectadas dentro dos critérios empregados. Validação demonstrativa; não equivale à certificação cadastral ou topográfica.

## Privacidade e finalidade

Os nomes de titulares da base fornecida foram substituídos por identificadores demonstrativos. Os demais atributos, endereços, valores, datas e situações representam exclusivamente uma simulação. As geometrias não têm valor cadastral, registral ou legal.

## Autor do portfólio

Joel Feitosa — Engenheiro Florestal, atuação em geoprocessamento, cadastro territorial e automação de processos.

[LinkedIn](https://www.linkedin.com/in/joel-feitosa/)
