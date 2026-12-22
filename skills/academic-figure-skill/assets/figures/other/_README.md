# 其他图类型（长尾资产）

在此放置**尚无**专用子 skill 的图类型的生产脚本。Hub 的长尾处理器把它们用作模式级参考。

按图类型组织，文件命名要清晰：

```
other/
├── manhattan_gwas.R
├── manhattan_gwas.png
├── umap_cell_types.py
├── umap_cell_types.png
├── sankey_pathway.py
├── circos_genome.R
├── survival_km.R
├── venn_upset.R
├── phylogenetic_tree.R
├── network_interactome.py
├── gsea_bubble.R
├── protein_domain.py
└── ...
```

## 何时升级为子 skill

当本目录中某个图类型积累了 5 个以上请求模式和 3 个以上生产脚本时，考虑：
1. 在项目根目录创建专用子 skill 目录
2. 把脚本从 `other/` 移到新子 skill 的 `assets/figures/` 目录
3. 添加包含领域专业知识的六节式 SKILL.md
