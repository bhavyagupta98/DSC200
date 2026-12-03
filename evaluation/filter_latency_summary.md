# Filter Query Latency

![Latency trends](filter_latency_trends.png)

| Scale | Rows | Query | Query Type | P95 (ms) | Max (ms) |
|---:|---:|---|---|---:|---:|
| 25% | 59,897 | summary_statistics | simple | 3.405 | 3.482 |
| 25% | 59,897 | summary_statistics | compound | 3.554 | 3.949 |
| 25% | 59,897 | temporal_trends | simple | 3.507 | 3.742 |
| 25% | 59,897 | temporal_trends | compound | 4.067 | 4.355 |
| 25% | 59,897 | severity_distribution | simple | 3.626 | 3.837 |
| 25% | 59,897 | severity_distribution | compound | 3.805 | 3.956 |
| 25% | 59,897 | collision_type_distribution | simple | 3.681 | 3.989 |
| 25% | 59,897 | collision_type_distribution | compound | 4.423 | 4.572 |
| 25% | 59,897 | geographic_hotspots | simple | 4.085 | 4.373 |
| 25% | 59,897 | geographic_hotspots | compound | 4.307 | 4.711 |
| 50% | 119,794 | summary_statistics | simple | 3.495 | 6.155 |
| 50% | 119,794 | summary_statistics | compound | 3.628 | 4.108 |
| 50% | 119,794 | temporal_trends | simple | 3.657 | 3.788 |
| 50% | 119,794 | temporal_trends | compound | 4.734 | 9.398 |
| 50% | 119,794 | severity_distribution | simple | 3.800 | 3.922 |
| 50% | 119,794 | severity_distribution | compound | 4.070 | 9.265 |
| 50% | 119,794 | collision_type_distribution | simple | 3.805 | 8.465 |
| 50% | 119,794 | collision_type_distribution | compound | 5.342 | 5.582 |
| 50% | 119,794 | geographic_hotspots | simple | 4.439 | 4.725 |
| 50% | 119,794 | geographic_hotspots | compound | 4.822 | 7.640 |
| 75% | 179,691 | summary_statistics | simple | 3.598 | 3.808 |
| 75% | 179,691 | summary_statistics | compound | 3.767 | 3.850 |
| 75% | 179,691 | temporal_trends | simple | 3.734 | 3.813 |
| 75% | 179,691 | temporal_trends | compound | 4.939 | 5.230 |
| 75% | 179,691 | severity_distribution | simple | 3.954 | 4.061 |
| 75% | 179,691 | severity_distribution | compound | 4.218 | 4.291 |
| 75% | 179,691 | collision_type_distribution | simple | 4.012 | 4.067 |
| 75% | 179,691 | collision_type_distribution | compound | 5.582 | 5.768 |
| 75% | 179,691 | geographic_hotspots | simple | 4.667 | 4.813 |
| 75% | 179,691 | geographic_hotspots | compound | 5.092 | 5.177 |
| 100% | 239,588 | summary_statistics | simple | 3.672 | 6.458 |
| 100% | 239,588 | summary_statistics | compound | 4.000 | 4.612 |
| 100% | 239,588 | temporal_trends | simple | 4.062 | 4.395 |
| 100% | 239,588 | temporal_trends | compound | 5.124 | 6.317 |
| 100% | 239,588 | severity_distribution | simple | 4.239 | 4.448 |
| 100% | 239,588 | severity_distribution | compound | 4.608 | 5.414 |
| 100% | 239,588 | collision_type_distribution | simple | 4.513 | 7.619 |
| 100% | 239,588 | collision_type_distribution | compound | 6.366 | 7.054 |
| 100% | 239,588 | geographic_hotspots | simple | 4.925 | 6.203 |
| 100% | 239,588 | geographic_hotspots | compound | 5.407 | 6.034 |
