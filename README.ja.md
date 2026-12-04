# CAD Geometry Test Suite

[English](README.md) · [Deutsch](README.de.md)

CADの読み込みや幾何計算の回帰テスト、授業の演習に使えるサンプル集です。DXF 24件、STEP 15件、JWW/JWC 11件を収録しています。[マニフェスト](fixtures/manifest.json)には、各ファイルの期待値、単位、許容誤差、算出根拠、出典、SHA-256を記載しています。

| ダウンロード | 確認できる項目 |
| --- | --- |
| [JWW/JWC ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-jww-jwc-v0.2.0.zip) | 日本語注記、レイヤグループ、異なる縮尺の混在、旧形式のJWC |
| [DXF ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-dxf-v0.2.0.zip) | 輪郭の接続許容差、ブロック変換、モデル空間とペーパー空間、文字コード |
| [STEP ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-step-v0.2.0.zip) | AP203・AP214・AP242、インチからmmへの変換、アセンブリ、ワイヤ形状 |

[平面参考図のプレビュー](docs/previews/jww-floor-plan.png)では、縮尺1:50の外周が用紙上160 × 100 mm、実寸8,000 × 5,000 mmです。1:100と1:50が混在する図面では、レイヤグループごとの縮尺を使ってください。正常なサンプルに加えて、破損と形式不一致の検証用ファイルも収録しています。

テストの実行方法は[英語版README](README.md#run-the-checks)を参照してください。JWW/JWCはezjwwで検証しており、JWCの正常例は1つのレイアウトに限ります。Jw_cad本体での印刷結果やフォント置換の挙動は、利用環境で別途確認してください。

自作サンプルとコードは[MITライセンス](LICENSE)で配布しています。ezjww由来のJWCについては[ライセンスと出典](THIRD_PARTY_NOTICES.md)を確認してください。管理はOnlineCADToolsが行っています。研究等で使う際は、[使用した版を明記](CITATION.cff)してください。
