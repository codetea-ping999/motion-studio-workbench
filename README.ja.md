# Motion Studio Workbench

動画生成・モーション制作・編集の6技術を、役割、依存条件、権利、映像検証で分けた設計・評価キットです。生成アプリや一括インストーラではありません。

[English](README.md) · [固定ソース一覧](sources.lock.json) · [制作・合格ゲート](docs/WORKFLOW.md) · [権利・安全](docs/RIGHTS.md)

| 要素 | 上流 | コードライセンス表記 | 評価の要点 |
|---|---|---|---|
| エージェント工程 | [Hypit](https://github.com/hypit-ai/hypit) | 独自条件付き | 原作・権利が確認済みの企画のみ。商用再配布・SaaSに別条件 |
| 動画生成エンジン | [LTX-2](https://github.com/Lightricks/LTX-2) | Apache-2.0 | 現READMEの2.5重み等約66GiB。重み別条件 |
| 動画生成GUI | [LTX Desktop](https://github.com/Lightricks/LTX-Desktop) | Apache-2.0 | NVIDIA 24GB以上、Mac Apple Silicon 48GB推奨（上流目安） |
| 研究用生成 | [Open-Sora](https://github.com/hpcaitech/Open-Sora) | Apache-2.0 | mainの2.0は11B、GitHub latest Release v1.3とは区別 |
| 手動編集 | [OpenCut](https://github.com/OpenCut-app/editor) | MIT | main書き直し中。新API・MCP・headlessは将来項目 |
| 宣言的編集 | [editly](https://github.com/mifi/editly) | MIT | Node.js、FFmpeg、ネイティブ依存。latestタグはRC |

### 最初の1本
1. 手持ちの権利確認済み映像・音声または無音の素材で、編集→書き出し→再生まで先に確立。
2. 必要な場合だけ別環境に生成候補を1つ。モデルと重みの規約、外部通信、VRAM、ディスク、予算確認を先行。
3. 顔・手・輪郭・動きの連続性、カット・字幕・音映像同期、ファイルの再生を確認。効率だけで作品品質合格にしない。
4. 修正は限定。元作品を上書きせず、公開は人間の判断。既存作品の再現や無断素材・声・顔の利用は行わない。

```bash
python workbench.py validate
python workbench.py plan --profile edit-existing
python workbench.py plan --profile desktop-generation --editor opencut
python workbench.py plan --profile research-generation --engine ltx2
python workbench.py template --profile research-generation --engine open-sora
```

2026-12-30 UTCのGitHub公開メタデータと固定READMEを参照。実際のインストール、生成、モデル推論、既存アプリ統合、作品制作は未実施。CLIの検証はデータ構造・計画・記録の確認であり、映像そのものの合格ではありません。
