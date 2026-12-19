# reskydive

OpenAI Skydive の体験を再現し、改善するための自作 computer use。
既存 OSS（ThinkFlowLab openSkydive / Valen Open Skydive / Freefall 等）は
LLM の使用を避ける方向（観測を小さくする、固定コマンドをローカル実行、
decision model への分担）で作られており、本家の体験には届いていない。
このリポジトリは逆に、本家の形に寄せる。

## 方針

- 全部を LLM に任せ、画面と音声を流し続け、推論の途中に新しい画面を
  差し込む形が本家に最も近い、という前提で進める。
- 既存 OSS の「LLM を使わない」最適化は採用しない。それは遅延・コスト・
  プライバシーのための意図した設計だが、体験再現とは方向が逆になる。

## 本家特有の機能（再現対象）

1. 連続ストリーム知覚: スクリーンショットのターン制を廃止し、画面と
   音声を常時流す。
2. 知覚・推論・行動の重なり: 話し終わる前に実行を始め、途中の訂正を
   吸収する。
3. 時間的 grounding: スピナー・進捗・アニメーションの変化が見える。
4. オーバーレイ注釈: 画面上に描画・ハイライト・注釈を重ねる。
5. 割り込み可能性: ユーザー入力を常に優先し、マウス操作で制御が戻る。
6. リアルタイム安全監視: 実行前の同期チェック。

モデル自体は既存 computer use と同じ GPT-6.1 Terra と公表されており、
速さはループ側の作り替えによるもの。reasoning effort と
ファインチューニングの有無は未公表。

## 制約（調査済み）

- 公開 API は生成途中に新しい画像を差し込む口がない。realtime 系でも
  フレームの反映はターン切り替え時。
- reasoning は封印して返る（OpenAI encrypted_content / Anthropic
  signature / Gemini thought_signature）。途中までの reasoning を
  保存して画像と組み立て直す案は公開 API では成立しない。
  ローカル／自前推論エンジンでは成立する（vLLM streaming input は
  生成を止めずに累積プロンプトへ追記でき、KV キャッシュを再利用する）。
- 止めて prefill で画像を差し込む方式は、TTFT の固定費が効くため
  ローカル運用では採用しない。試すなら prefill の速いプロバイダーで。

## 方向の候補

1. async tool calling を再現するハーネス（Unreal Agent 方式）と組み合わせ、
   待ち時間を推論で埋める。既存の Skydive 系 OSS には入っていない。
2. prefill の速いプロバイダーで、止めて差し込む方式を小さく試す。
3. 推論エンジンを自分で持ち、streaming input で生成途中に観測を差し込む。
   モデル側の訓練条件が残る。

## 経緯

- 2026-12-20 に本家特有機能、既存 OSS の実装、改善案、async tool
  calling、推論エンジン側の注入可否、reasoning の封印仕様を調査。
- ThinkFlowLab 版 openSkydive は base URL の変更がうまくいかず使えないため
  アンインストール済み。
- 既存 OSS の体験の悪さをバイブコーディングのスコープ拡大のせいと
  見ていた前提は崩れた。自作しても本家の体験再現は至難で見通しは良くない、
  という評価の上で、それでも自作する。

## 動く最小版（2026-12-20）

macOS 上で、画面取得 → モデル判断 → クリック／入力のループが回る最小版。
モデルは OpenAI 互換エンドポイントで、base URL を自由に差し替えられる。

```sh
export RESKYDIVE_BASE_URL="https://api.openai.com/v1"  # 任意の互換URL
export RESKYDIVE_API_KEY="..."
export RESKYDIVE_MODEL="..."
python3 -m reskydive "Safariを開いてexample.comを表示して"
```

前提: スクリーンショットとアクセシビリティの許可。
現状は最新フレームを間隔送信する近似で、本家の常時ストリームではない。
