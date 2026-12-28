# opencode-free-models-dashboard

OpenCode 用の無料モデル管理ダッシュボードです。  
`awesome-free-ai-apis` の情報を参照しつつ、ローカルの OpenCode 利用履歴から推定利用率を可視化します。

## 機能

- 無料モデルの早見表（S/A/B ランク）
- プロバイダ状態の確認（APIキー有無 / Live疎通 / 公開制限）
- ローカル利用量の集計（1h / 24h / 7d の req/token）
- 公開制限に対する**推定利用率%**（ローカル実測ベース）
- モデルIDのワンクリックコピー（GUI）
- `opencode` 起動時にGUIを新規ブラウザウィンドウで自動オープン（ラッパー）

## 注意

- 利用率は**概算**です。OpenCode のローカルDB (`~/.local/share/opencode/opencode.db`) を読み取り専用で集計し、公開制限と比較しています。
- 他端末/他アプリの使用量、共有IP制限、プロバイダ側の実際の残量は反映されません。
- 正確な上限判定は API の `429` を確認してください。

## 含まれるファイル

- `refresh_free_models.py` / `refresh-free-models.sh` - 状態更新・早見表生成
- `free-models-status.sh` - キー状態の簡易確認
- `free-models-gui.py` - ローカルWeb GUI
-`open-free-models-gui.sh` - GUI起動/ブラウザ起動
- `bin/opencode-wrapper.sh` - `opencode` 起動時にGUIを開くラッパー
- `bin/free-models-gui` - GUI手動起動コマンド
- `opencode.providers.example.json` - OpenCode provider設定例

## インストール

```bash
# ファイル配置
mkdir -p ~/.config/opencode ~/.local/bin ~/.local/share/applications
cp refresh_free_models.py refresh-free-models.sh free-models-status.sh \
   free-models-gui.py start-free-models-gui.sh open-free-models-gui.sh \
   ~/.config/opencode/
cp bin/free-models-gui ~/.local/bin/
cp bin/opencode-wrapper.sh ~/.local/bin/opencode   # 既存 opencode を包むラッパー
cp opencode-free-models-dashboard.desktop ~/.local/share/applications/
chmod +x ~/.config/opencode/*.sh ~/.config/opencode/*.py ~/.local/bin/free-models-gui ~/.local/bin/opencode
```

`~/.local/bin` が `PATH` で `/usr/bin` より前にあることを確認してください。

## 使い方

```bash
# GUIを開く
free-models-gui

# 状態を更新（Live確認あり）
~/.config/opencode/refresh-free-models.sh

# 高速更新（probeなし）
~/.config/opencode/refresh-free-models.sh --no-probe
```

通常どおり `opencode` を起動すると、ダッシュボードが新規ブラウザウィンドウで開きます。

## データソース

- モデル/制限情報: [awesome-free-ai-apis](https://github.com/RitOnchain/awesome-free-ai-apis)
- ローカル使用量: `~/.local/share/opencode/opencode.db`（read-only）

## ライセンスと注意

- 本プロジェクトは MIT License のもとで公開されています。詳細は `LICENSE` を参照してください。
- これは非公式の個人用ツールであり、OpenCode および掲載されている各プロバイダとは関係ありません。
- モデルや制限に関する情報は `awesome-free-ai-apis` を参照しています（出典リンクは上記のデータソース欄を参照してください）。
- 各プロバイダの無料枠は、その利用規約の範囲内でのみ利用してください。本ツールはレート制限や認証を回避するものではありません。
- 利用率はローカルデータに基づく推定値です。
- `bin/opencode-wrapper.sh` を `~/.local/bin/opencode` としてインストールし、`PATH` で本来の `opencode` より前に置くと、`opencode` コマンドはこのラッパーにシャドウされ、起動時に GUI が自動で開きます。インストールする前に、この動作を理解してください。
