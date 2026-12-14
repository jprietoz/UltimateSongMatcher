# Embedding map (eval, 55 songs)

Cosine silhouette on the full embeddings (higher = songs with the same label sit closer together; about 0 = no grouping). Families with one song are left out. The t-SNE figure only illustrates this.

| method | situation_family | emotion_family |
|---|---|---|
| bge_m3 | -0.015 | -0.019 |
| qwen3_emo | -0.025 | 0.014 |
| qwen3_sit | -0.029 | -0.023 |

Figure: `results/figures/embedding_map_eval.png`.
