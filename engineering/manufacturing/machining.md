# 切削加工 (Machining)

## 概要 (Overview)

切削加工 (machining) は、工具で材料の不要な部分を切りくずとして削り取り、形を出す加工である。工作物を回す旋削 (turning)、工具を回すフライス削り (milling)、穴あけ (drilling) が代表的な方法になる。専用の型を使わずに立体の形状を作れるが、削った分の材料は切りくずになる。

本稿は、金属を対象とする NC 旋盤とマシニングセンタの切削加工を分析する。扱う内容は、(1) 切削力と熱、(2) 工作機械の構造と誤差、(3) 工具の摩耗と寿命、(4) びびり振動、(5) 5 軸加工、(6) 安全とセキュリティである。砥石による研削、放電加工、個別の工具材種の選定は対象外とする。板を曲げて形を作る加工は [`sheet-metal-fabrication.md`](sheet-metal-fabrication.md) で扱う。

## 方法論 (Methodology)

- **誤差と生産性の限界を、原因ごとに分けて調べる。** 加工の結果は、機械、工具、工作物、切削条件の組み合わせで決まる。熱、摩耗、振動、機械の幾何誤差を順に取り上げ、それぞれがどの条件で限界になるかを整理する。
- **手計算できる式で桁をつかむ。** 切削動力、工具寿命、安定限界、5 軸の姿勢誤差を簡単な式で示す。実際の条件は、工具メーカーの推奨値と試し削りで決める。
- **典拠を使い分ける。** びびり振動と 5 軸の誤差は査読論文と国際会議の論文に、基本式は大学の講義資料に、日本の規制は法令と行政の資料に依拠する。機械や計測器のメーカーと業界誌の記述は、その旨を本文か脚注に示す。
- **試算を区別する。** 「試算」と記した数値は、仮定した値を式に入れた結果であり、測定値ではない。規制と規格の情報は 2026-12-26 時点のものである。

## 発見事項 (Findings)

1. **切削速度を上げる代償は、工具寿命に大きく表れる。** Taylor の式で指数 `n` を 0.25 とすると、速度を 20 % 上げただけで寿命は約半分になる（試算）。ただし `n` は工具と工作物の組み合わせで変わり、超硬工具だけでも文献値は 0.2〜0.5 に分かれる[^karandikar]。

2. **びびり振動は、切込みを減らす以外の方法でも避けられる。** 再生びびりの安定限界は主軸の回転数によって上下する。回転数を選べば、同じ機械と工具でも深く切り込めることがある[^altintas2020]。本稿の計算例では、40,000 rpm での限界は 0.9 mm、30,000 rpm では 3.1 mm だった（試算）。

3. **回転数を選ぶ効果が大きいのは高速側である。** 低速側では安定な領域どうしの間隔が狭く、狙って選びにくい[^urbikain]。その代わり、低速では工具の逃げ面と加工面の接触による減衰（プロセスダンピング）が働き、限界の切込みが増えることがある[^altintas2020][^urbikain]。

4. **熱変形は、機械の誤差の主要な原因の一つである。** ETH チューリッヒの研究者らは、熱による誤差が工作物の幾何誤差の最大 75 % を占めうるとする[^lang]。1967 年の報告でも、40〜70 % 程度とする専門家の見方が示されていた[^bryan1967]。いずれも機械と条件による値であり、どの機械にも当てはまる割合ではない。

5. **送り軸の精度は、位置をどこで測るかに左右される。** モータ側のエンコーダで位置を求める方式では、ボールねじの熱膨張がそのまま誤差になる。計測器メーカーの HEIDENHAIN は、0.1 mm 程度の誤差が生じうるとしている[^heidenhain]。

6. **5 軸機では、軸どうしの組付け誤差が大きな割合を占めることがある。** ある 5 軸機を切削せずに測った結果では、直線軸どうしの直角度のずれと回転軸の傾きや位置のずれ（リンク誤差）が、平均誤差の約 73〜87 % を占めた[^andolfatto]。1 台での結果だが、送り軸を個別に調整するだけでは足りない場合があることを示している。

7. **5 軸加工の特異点は、機械の剛性や NC の性能とは別の問題である。** 工具の軸が回転軸の一つと平行に近づくと、わずかな姿勢の変化に対してもう一つの回転軸が大きく回る。ある加工例の計算では、最高約 25 rpm の軸に約 200 rpm が必要になった[^cripps]。

## アーキテクチャ (Architecture)

### 加工系の全体像 (Machining System)

```mermaid
flowchart LR
    CAM["CAM<br/>工具経路・条件"] --> NC["NC 装置<br/>補間・座標変換"]
    NC --> AX["送り軸<br/>サーボ・ボールねじ"]
    NC --> SP["主軸"]
    AX --> TIP["工具と工作物の<br/>相対位置"]
    SP --> TOOL["ホルダと工具"]
    TOOL --> TIP
    TIP --> CUT["切削<br/>力・熱・切りくず"]
    CUT --> PART["加工面と寸法"]
    CUT -.->|"たわみ・振動"| TIP
    CUT -.->|"摩耗"| TOOL
    HEAT["熱源<br/>主軸・ねじ・室温"] -.->|"熱変形"| AX
    PART -.->|"測定と補正"| NC
```

凡例: 実線は指令、動き、加工の流れ、点線は誤差の要因と測定による補正を表す。

図の「たわみ・振動」の矢印が、びびり振動の原因になる。切削力が工具を動かし、動いた工具が次の切削力を変える。機械が正しく指令どおりに動いていても、この輪が不安定になれば加工面は荒れる。

### 工作機械の構造 (Machine Structure)

工作機械は、工具から工作物までを、主軸、コラム、ベッド、テーブルでつないだ輪とみなせる。切削力はこの輪を通って伝わる。輪の一部が柔らかければ、ほかの部分をいくら硬くしても、工具と工作物の相対位置はずれる。

| 要素 | 役割 | 主な誤差・限界 |
|---|---|---|
| ベッド・コラム | 力を受け、基準を保つ | たわみ、振動、熱変形 |
| 案内面 | 直線運動を拘束する | 真直度、軸どうしの直角度 |
| ボールねじ・リニアモータ | テーブルや主軸頭を送る | ねじの熱膨張、反転時の遅れ |
| 主軸 | 工具または工作物を回す | 振れ、発熱による伸び、動剛性 |
| ホルダと工具 | 切れ刃を保持する | 突き出しによるたわみ、振れ |

**構造材。** 鋳鉄と、鉱物の骨材を樹脂などで固めたミネラルキャスト（mineral casting。ポリマーコンクリートとも呼ぶ）を比べると、次のようになる[^kepczak]。

| 性質 | ミネラルキャスト | 鋳鉄 |
|---|---|---|
| ヤング率 | 15〜40 GPa | 80〜140 GPa |
| 密度 | 2,100〜2,400 kg/m³ | 7,150〜7,250 kg/m³ |

ミネラルキャストの減衰は、鋳鉄の 4〜7 倍とする文献がある[^kepczak]。一方、花崗岩とエポキシの複合材の梁を測った別の研究では、対数減衰率が 0.061 対 0.021 で、差は約 3 倍だった[^piratelli]。配合や試験体が違うので、倍率をそのまま設計値には使えない。ヤング率は鋳鉄より低いため、同じ形のまま材料だけを替えると剛性は下がる。断面を大きくして補う必要がある。

材料の減衰だけで機械全体の減衰が決まるわけでもない。接合部や主軸、工具の取付けも振動に影響するため、最終的には組み上がった機械の工具先端で応答を測る。

### 送り軸の位置検出 (Position Feedback)

送り軸の位置を測る方法は 2 つに分かれる。

- **セミクローズドループ**: モータ側の回転角とねじのピッチからテーブルの位置を求める。ねじが温まって伸びても、NC 装置には見えない。
- **フルクローズドループ**: リニアエンコーダでテーブルの位置を直接測る。ねじの伸びは位置制御の中で補正される。

長さ 1 m のボールねじは、1 °C の温度上昇で約 11 µm 伸びる[^heidenhain]。HEIDENHAIN の試験では、片側固定・片側自由の支持で毎分 10 m の送り（停止を含む平均では毎分約 4 m）を繰り返すと、固定側から最も遠い位置が 40 分以内に 110 µm を超えてずれた。リニアエンコーダを使うと、ずれは無視できる程度だった[^heidenhain]。同社はリニアエンコーダのメーカーなので、効果の大きさは自社製品に有利な条件の結果である可能性を考えて読む必要がある。

フルクローズドループにしても、主軸の伸びやコラムの傾きは残る。測っているのはテーブルの位置であり、工具の先端ではないためである。

### 5 軸機の構成 (Five-Axis Configurations)

5 軸機は、直線 3 軸に回転 2 軸を加えた機械である[^oyama]。回転軸をどこに置くかで、大きく 3 つに分けられる[^chu][^mms101]。

| 構成 | 回転軸の位置 | 向く工作物 | 弱点 |
|---|---|---|---|
| テーブル・テーブル型 | 2 軸ともテーブル側 | 小物、割出し加工 | テーブルの剛性と角度誤差。工作物ごと傾ける必要がある |
| ヘッド・テーブル型 | 主軸側とテーブル側に 1 軸ずつ | 小物から中物の凹凸形状 | 大径の部品の深い部分に届きにくい |
| ヘッド・ヘッド型 | 2 軸とも主軸側 | 大型の部品、深いくぼみ | 主軸頭の剛性と可動範囲 |

「向く工作物」と「弱点」の欄は、業界誌の整理[^mms101]を基にした一般的な傾向である。機種ごとの優劣を示すものではない。

使い方は 2 つに分かれる。**割出し 5 軸 (3+2)** では、回転軸で姿勢を決めて固定し、直線 3 軸で削る。**同時 5 軸**では、5 つの軸を同時に動かす。どちらも一度の取付けで多くの面を加工でき、付け直しによる誤差を減らせる[^mms101][^mmscase]。割出しで足りる形状なら、同時に動く軸が少ないぶん、後で述べる特異点や回転軸の追従の問題を避けやすい。

## 技術詳細 (Technical Details)

### 切削の力学 (Cutting Mechanics)

工具が進むと、材料は刃先の前の狭い領域でせん断され、切りくずになる。このせん断面と切削方向のなす角をせん断角 `φ` と呼ぶ。Merchant のモデルは、切削のエネルギーが最小になるように `φ` が決まると仮定する[^mit2004-7]。

`φ = 45° + α/2 − β/2`

`α` は工具のすくい角、`β` は工具と切りくずの摩擦角である。すくい角を大きくするか摩擦を減らすと `φ` が大きくなり、切りくずは薄く、せん断ひずみは小さくなる。つまり、切れ味のよい刃と潤滑は切削力を下げる。ただし刃先は細くなり、欠けやすくなる。

切削に要る力と動力は、材料ごとの係数を使って見積もる。

`F_c ≈ K_s · a_p · f`、`P = F_c · v_c = u · Q`

`F_c` は主分力、`K_s` は比切削抵抗、`a_p` は切込み、`f` は 1 回転あたりの送り、`v_c` は切削速度、`Q` は単位時間に削る体積、`u` は単位体積あたりのエネルギーである。MIT の講義資料は、機械の効率を 80 % と見込んだモータ側の `u` を次のように示している[^mit2004-7]。

| 材料 | `u`（W·s/mm³） |
|---|---|
| アルミニウム合金 | 0.4〜1.1 |
| 鋳鉄 | 1.6〜5.5 |
| ニッケル合金 | 4.9〜6.8 |
| 鋼 | 2.7〜9.3 |

鈍った工具では、この値に 1.25 を掛ける[^mit2004-7]。計算例として、`v_c` = 200 m/min、`f` = 0.2 mm、`a_p` = 2 mm で鋼を旋削すると、`Q` は約 80 cm³/min になる。モータの動力は 3.6〜12.4 kW である（試算）。材料の幅がこれほど広いので、機械の能力ぎりぎりで使うときは、実際の鋼種の値を調べる必要がある。

**熱。** 切削に使った動力の多くは熱に変わる。MIT の講義資料は、動力の内訳をせん断で約 75 %、切りくずと工具の摩擦で約 20 %、その他で約 5 % としている[^mit2025]。発生した熱が切りくず、工具、工作物にどう分かれるかは、切削速度と材料の熱特性で変わる。既存のモデルは、工具に入る割合を定量的に予測するには不十分だとする総説もある[^akbar]。このため本稿では、熱の配分に決まった割合を示さない。

**理論粗さ。** 旋削の加工面には、刃先の丸み `r_ε` と送り `f` で決まる山が残る。`f` が `r_ε` より十分小さければ、山の高さは幾何学的に次の値になる。

`R_th ≈ f² / (8·r_ε)`

`f` = 0.2 mm、`r_ε` = 0.8 mm なら約 6.3 µm である（試算）。実際の面は、構成刃先、摩耗、振動が加わるため、これより粗くなると考えて条件を決める。

### 工具の摩耗 (Tool Wear)

工具の損傷は、いくつかの現象が同時に進む[^johansson]。どれが寿命を決めているかによって、対処は変わる。

| 損傷 | 場所 | 主な仕組み | 影響 |
|---|---|---|---|
| 逃げ面摩耗 (flank wear) | 加工面とこすれる面 | 引っかきと凝着[^ksu] | 寸法のずれ、力と発熱の増加 |
| クレータ摩耗 (crater wear) | 切りくずが流れるすくい面 | 拡散。温度が高いほど進む[^ksu] | 刃先が弱くなり、欠けにつながる |
| 境界摩耗 (notch wear) | 切込みの境目 | 加工硬化した層や酸化の影響 | 局所的な欠け、ばり |
| チッピング・欠損 | 切れ刃 | 断続切削の衝撃、振動、熱の繰り返し | 突然使えなくなる |
| 構成刃先 (built-up edge) | 切れ刃 | 工作物の材料の付着 | 加工面の荒れ、はがれるときの欠け |

逃げ面摩耗の幅 `VB` は、はじめに速く増え、次に一定の割合で進み、最後に急に増える。実験でよく使われる寿命の基準は、摩耗が均一なら平均幅 `VB_B` = 0.3 mm、不均一なら最大幅 `VB_max` = 0.6 mm である[^daicu]。旋削工具の寿命試験の手順は ISO 3685 が定めている[^iso3685]。この基準は工具を比べるための約束であり、仕上げ加工で寸法や粗さが先に外れるなら、もっと早く替える。

**仕組みは条件で切り替わる。** 超硬工具で Ti-6Al-4V を旋削した実験では、低い速度と送りでは材料の付着に伴って工具の粒子がむしり取られる摩耗が、中程度から高い速度と送りでは拡散による摩耗が支配的だった。切削速度を 60 m/min から 115 m/min に上げると、クレータ摩耗の速さは 25 倍になった（送り 0.15 mm/rev）[^saketi]。チタン合金は熱伝導率が低く、化学的に反応しやすい。熱が刃先の近くに残り、高温で拡散が進むため、速度を上げにくい。

### 工具寿命と経済的な速度 (Tool Life & Economics)

Taylor の工具寿命式は、切削速度 `v` と寿命 `T` を次のように結びつける。

`v · Tⁿ = C`

`C` は寿命が 1 分になる速度である。`n` が小さいほど、寿命は速度に敏感になる。

| 出典が示す条件 | `n` | 速度を 20 % 上げたときの寿命（試算） |
|---|---|---|
| 高速度鋼の計算例[^basrah] | 0.125 | 約 23 % |
| 超硬（被覆なし）[^karandikar] | 0.2〜0.25 | 約 40〜48 % |
| 超硬と鋼[^karandikar] | 0.3〜0.5 | 約 54〜69 % |
| セラミックス[^mit2004-8] | 0.7 | 約 77 % |

この式が成り立つのは、速度と寿命を両対数で描いて直線になる範囲に限られる。低速では構成刃先が、高速では工具の塑性変形が支配的になり、式から外れる[^johansson]。ある速度で求めた `n` と `C` を、試験の範囲外に延ばして使ってはならない。

寿命が分かれば、費用が最小になる速度を計算できる。工具の交換時間を `t_c`、切れ刃 1 つの費用を `C_t`、機械と作業者の時間あたりの費用を `C_o` とすると、費用が最小になる寿命は次のとおりである[^basrah]。

`T_cost = (1/n − 1) · (t_c + C_t/C_o)`

生産量が最大になる寿命は、`C_t` の項を除いた `T_prod = (1/n − 1) · t_c` になる[^basrah]。`n` = 0.25、`t_c` = 1 分、`C_t` = 300 円、`C_o` = 100 円/分なら、`T_cost` は 12 分、`T_prod` は 3 分である（試算）。この 2 つの間が、費用と生産量のどちらを優先するかで選ぶ範囲になる。工具を長持ちさせること自体を目標にすると、機械の時間を余計に使う。

ただし、この計算は交換にかかる時間と費用しか見ていない。無人運転の途中で工具が折れて高価な工作物を損なうおそれがあるなら、寿命のばらつきを見込んで早めに替える。

### びびり振動の仕組み (Regenerative Chatter)

振動には 2 種類ある。**強制振動**は、断続切削や主軸の振れのような外からの周期的な力で起こる。**びびり (chatter)** は、切削そのものが振動を育てる自励振動である。生産現場で最も多く見られるのは、再生びびりと呼ばれる種類である[^altintas2020]。

再生びびりは次の順に進む。

1. 工具がわずかに振れ、加工面に波が残る。
2. 1 回転後（フライスでは次の刃が来たとき）に、その波の上を削る。
3. 前の波と今の振動の位相がずれていると、切りくずの厚さが周期的に変わる。
4. 厚さに応じて切削力が変わり、工具をさらに振らせる。

```mermaid
flowchart LR
    H0["設定した<br/>切りくず厚さ"] --> SUM(("差"))
    SUM --> KS["切削力<br/>K_s × 切削幅 b"]
    KS --> G["機械と工具の応答<br/>G(ω)"]
    G --> Y["現在の振動 y(t)"]
    Y -->|"いまの変位"| SUM
    Y --> D["1 周期の遅れ T"]
    D -->|"前の刃が残した波 y(t−T)"| SUM
```

凡例: 矢印は信号の流れを表す。「差」では、設定した厚さに前の波を加え、現在の変位を引く。

これは、時間遅れを含むフィードバック系の安定問題である。むだ時間が安定性を損なう仕組みは [`frequency-response-stability-margins.md`](../../foundations/control-theory/frequency-response-stability-margins.md) を参照。

### 安定限界線図 (Stability Lobe Diagram)

旋削のように切削力の向きが一定の場合、限界の切削幅は次の式になる[^tyler]。

`b_lim = −1 / (2 · K_s · Re[G(ω_c)])`

`G` は切削力から加工面に垂直な変位までの周波数応答、`ω_c` はびびりの角周波数である。解があるのは `Re[G]` が負になる周波数だけで、これは固有振動数より少し高い側にあたる[^altintas2020]。回転数は、びびりの振動数 `f_c`（Hz）と、前後の波の位相差 `ε` から決まる[^tyler]。

`f_c / Ω = N + ε/(2π)`、`ε = 2π − 2·arctan(Re[G] / Im[G])`

`Ω` は毎秒の回転数、`N` = 0, 1, 2, … はロブ（安定限界の山と谷）の番号である。1 自由度の系では、どの回転数でも安定になる切削幅の上限を次のように書ける[^altintas2020]。

`b_min = 2·k·ζ·(1 + ζ) / K_s`

`k` は剛性、`ζ` は減衰比である。**剛性と減衰は、同じ割合で効く**。片方だけに注目せず、積を大きくすることが目標になる。

次の擬似コードは、本稿の説明用に 1 自由度の線図を求めるものである。

```text
# Purpose: stability lobes of a single-degree-of-freedom turning system.
# Assumptions: linear cutting force, constant force direction, no process damping,
#              one revolution of delay. All quantities in SI units.
# Complexity: O(F * M) for F frequency samples and M lobes.
for r in frequency ratios slightly above 1:          # r = chatter freq. / natural freq.
    D   = (1 - r^2)^2 + (2 * zeta * r)^2
    Re  = (1 - r^2) / (k * D)                        # negative because r > 1
    Im  = -2 * zeta * r / (k * D)
    b   = -1 / (2 * Ks * Re)
    eps = 2 * pi - 2 * arctan(Re / Im)
    for N in 0 .. M-1:
        rpm = 60 * r * fn / (N + eps / (2 * pi))
        record (rpm, b)
the limit at a given rpm is the smallest b recorded there
```

`k` = 20 N/µm、`ζ` = 0.03、固有振動数 1,000 Hz、`K_s` = 2,000 N/mm² とした結果を示す（試算）。

| 回転数 | 限界の切削幅 |
|---|---|
| すべての回転数（`b_min`） | 0.62 mm |
| 20,000 rpm | 2.1 mm |
| 24,000 rpm | 0.78 mm |
| 30,000 rpm | 3.1 mm |
| 40,000 rpm | 0.94 mm |
| 60,000 rpm | 6.6 mm |

20,000、30,000、60,000 rpm は、1 秒あたりの切れ刃の通過数が固有振動数の 1/3、1/2、1 倍になる回転数である。前の波と今の振動がほぼそろうので、切りくずの厚さが変わりにくい。表の回転数ごとに、限界の 0.9 倍と 1.1 倍の切削幅で時間応答を数値計算すると、前者は減衰し、後者は成長した。

切れ刃が 1 枚の例なので、回転数は高い。`z` 枚刃のフライスでは切れ刃の通過が `z` 倍になり、狙う回転数は `60·f_n/(z·j)`（`j` = 1, 2, 3, …）が目安になる。4 枚刃で固有振動数 1,000 Hz なら、15,000、7,500、5,000 rpm である（試算）。実際の山の位置は少しずれるため、周辺で試し削りをして決める。

**フライス削りの場合。** 刃が回るにつれて力の向きが変わるので、上の式はそのままでは使えない。Altintas と Budak は、向きの変化を 1 周期の平均で置き換えて、限界の軸方向切込みを解析的に求める方法を示した[^altintas1995]。この方法が使えるのは、径方向の切込みが工具径の 1/4 より大きく、切れ刃の通過する振動数が固有振動数より低い範囲である。切込みが小さく断続が強い条件では、平均では表せない別の不安定な領域（周期倍分岐によるもの）が現れ、より高次の計算が要る[^altintas2008]。

### びびりを抑える方法 (Chatter Suppression)

| 方法 | 何を変えるか | 注意点 |
|---|---|---|
| 突き出しを短くする | 剛性 `k` を上げる | 固有振動数も変わるので、よい回転数も動く |
| 回転数を選ぶ | 波の位相差 `ε` | 先端の応答の測定か試し削りが要る。高速側で有効 |
| 切込みを減らす | `b` を `b_lim` より下げる | 確実だが、能率が落ちる |
| 不等ピッチの工具 | 刃ごとの時間遅れ | 設計した回転数の範囲で効く[^budak2003][^song] |
| 制振機構付きホルダ | 減衰 `ζ` を上げる | 対象の振動数に合わせて調整する |
| 回転数を周期的に変える | 時間遅れを一定にしない | もとは安定だった条件が不安定になることがある[^urbikain] |
| 低速で削る | プロセスダンピングを使う | 効果の大きさは実験で求める必要がある[^altintas2020] |

突き出しの効果は大きい。工具を一様な丸棒の片持ち梁とみなすと、先端の剛性は `k = 3πE·d⁴/(64·L³)` になる。直径 10 mm の超硬（ヤング率 600 GPa と仮定）では、突き出し 40 mm で約 13.8 N/µm、60 mm で約 4.1 N/µm になる。100 N の力でのたわみは、約 7 µm から約 24 µm に増える（試算）。1.5 倍に伸ばすだけで、剛性は 3 割以下に落ちる。

びびりかどうかは、音や加工面だけでなく、振動数でも見分けられる。強制振動は切れ刃の通過する振動数とその整数倍に現れ、再生びびりは機械や工具の固有振動数に近い、整数倍から外れた振動数に現れることが多い。

### 5 軸加工: 姿勢を変える利点 (Benefits of Tool Orientation)

工具か工作物を傾けると、工具を短くして障害物を避けられる[^mmscase]。前節のとおり、短い工具はたわみとびびりの両方に効く。

ボールエンドミルでは、工具を傾けることに別の意味がある。先端の中心は回転しても動かないので、切削速度が 0 になる。直径 `D` の工具を切込み `a_p` で使うとき、傾けない場合に実際に当たる最大の直径は次の値になる。

`D_eff = 2·√(a_p·(D − a_p))`

工具を角度 `θ` だけ傾けると、`D_eff = D·sin(θ + arccos(1 − 2a_p/D))` になる（かっこ内が 90° 以下の場合）。`D` = 10 mm、`a_p` = 0.2 mm では、傾けないと 2.8 mm、15° 傾けると 5.2 mm である。10,000 rpm での切削速度は、約 88 m/min から約 163 m/min に上がる（試算）。工具の呼び径だけで切削速度を計算すると、実際より速く見積もってしまう。

工具経路の間に残る山（カスプ）の高さは、工具の半径 `R` と経路の間隔 `p` で決まる。

`h ≈ p² / (8·R)`

`R` = 5 mm、`p` = 0.5 mm なら約 6.3 µm になる（試算）。同じ高さを保ったまま間隔を広げるには、`R` を大きくする。工具の側面に半径 80 mm の円弧があり、それを面に沿わせられれば、間隔は 4 倍の 2 mm にできる（試算）。5 軸機では、このような大きな円弧の工具や平らな底の工具を面に合わせて傾けられる。

### 5 軸加工: 座標変換と特異点 (Kinematics & Singularity)

CAM は、工作物から見た工具の先端の位置と軸の向き `(i, j, k)` を出力する。NC 装置はこれを 5 つの軸の動きに変換する。この機能は工具先端点制御 (TCP: tool center point) と呼ばれる[^li2021]。

A 軸で傾くテーブルの上に C 軸の回転テーブルが載る機械を考える。回転の正の向きを右ねじにとり、工作物側の回転を `Rx(A)·Rz(C)` とすると、工具の軸を機械の Z 軸に合わせる角度は次のようになる。

`A = ±arccos(k)`、`C = atan2(i, j)`（`A` > 0 の場合。`A` < 0 では `C` に 180° を加える）

符号は機械によって違うので、式はその機械の定義に合わせる必要がある。解が 2 組あるため、途中で組が切り替わると、回転軸が大きく動いて加工面に傷が残ることがある。

`k` = 1、つまり `A` = 0 では、`i` と `j` がともに 0 になり、`C` が決まらない。これが**特異点**である。その近くでは、工具の軸が傾きの向きと直角に動く速さに対し、C 軸は `1/sin(A)` 倍の速さで回る[^cripps]。

| `A` | 倍率 `1/sin(A)`（試算） |
|---|---|
| 5° | 約 11 |
| 1° | 約 57 |
| 0.5° | 約 115 |

Cripps らが加工例の経路を計算すると、特異点の近くで C 軸に約 200 rpm が必要だったが、機械の最高は約 25 rpm だった。工作物の取付けの向きを変えると、必要な回転は約 18 rpm まで下がった。実際に削った面でも、特異点の近くに出ていた変色が、向きを変えると出なくなった[^cripps]。対策には、このように取付けを変える方法のほか、工具の姿勢を少し傾けて特異点を通らない経路にする方法がある。ロボットの特異点も同じ考え方で扱える。詳しくは [`kinematics-dynamics.md`](../robotics/kinematics-dynamics.md) を参照。

**補間による誤差。** 回転を含む動きでは、各軸を直線的に補間しても、工具の先端は直線を描かない。回転中心から先端までが 200 mm で、2° 回る区間を先端の補正なしで動かすと、先端は弦から最大約 0.03 mm 外れる（試算）。NC 装置の TCP 機能か、CAM の側で区間を細かく分けて抑える。

滑らかにする処理を機械の軸の座標で行うと、大きな輪郭誤差が出ることもある。回転軸が反転する加工試験では、市販の NC で輪郭誤差が最大 0.16 mm（軸の位置データから計算した値）に達し、加工面には最大 0.14 mm の段差が残った。著者らのシミュレーションでは、工作物の座標で滑らかにすればこの誤差は生じなかったが、実機ではまだ確かめられていない[^li2021]。

### 5 軸加工: 幾何誤差と検査 (Geometric Errors & Testing)

回転軸の誤差は 2 つに分けて考える。

- **位置と姿勢の誤差 (location errors)**: 回転軸の平均線が、設計上の位置や向きからずれている量。角度によらず一定である。ISO 230-7 で定義されている[^ibaraki2010]。
- **角度によって変わる誤差**: 回転に伴う振れや傾きなど。1 つの回転軸について、並進 3 成分と回転 3 成分を角度の関数として表す[^ibaraki2010]。

Andolfatto らは、機械の構造に起因する誤差を 8 個の値で表した。内訳は、直線軸どうしの直角度が 3 個、A 軸の傾きが 2 個、C 軸の傾きが 2 個、A 軸と C 軸のずれが 1 個である[^andolfatto]。

小さな角度誤差でも、回転中心から離れると大きな位置誤差になる。0.001° の誤差は、200 mm 離れた点で約 3.5 µm にあたる（試算）。大きい工作物ほど、またテーブルの中心から離して取り付けるほど、回転軸の誤差が効く。

検査には次の方法がある。

| 方法 | 分かること | 限界 |
|---|---|---|
| 機上のタッチプローブで基準器を測る[^ibaraki2010] | 回転軸の位置、傾き、角度ごとの誤差 | 測定に使う直線軸の誤差が混ざる |
| R-test、ボールバー[^oyama][^li2021] | 軸を動かしたときの工具と工作物の相対誤差 | 切削力の影響は含まれない |
| 試験片の加工（ISO 10791-7）[^iso10791] | 切削を含めた仕上がりの精度 | 誤差の原因を分けにくい |

ISO 10791-7:2020 は、附属書 A に 5 軸のフランク削り向けの自由曲面の試験片を加えた。2025 年に見直され、現行版として維持されている[^iso10791]。機械が冷えた状態で補正しても、暖まると軸の位置は変わる。測定と補正は、実際の加工に近い温度の状態で行う。

### 熱変形の対策 (Thermal Error Control)

対策は、熱を減らす、変形を測って補正する、変形しても影響が出ないようにする、の 3 つに分けられる。

1. **熱の入り方をそろえる**: 暖機運転、室温の管理、主軸やねじの冷却。ただし、冷却装置で温度の変動を 1 K 未満に抑えるのは容易ではない。1 m のねじでは 1 K が約 11 µm にあたる[^heidenhain]。
2. **測って補正する**: 温度から変位を予測するか、機上のプローブで基準の位置を測り直す。ある 5 軸機の試験では、水溶性の切削油剤を流すと C 軸の温度上昇が約 15 °C から約 7 °C に減った。同じ試験で、C 軸の温度と Z 方向の誤差の相関係数は 0.98 を超えた[^lang]。著者らは、これは支配的な熱源が 1 つの場合の結果だとしている。
3. **工程で避ける**: 荒加工の熱が落ち着いてから仕上げる。精度の要る形状は、間を空けずに同じ工具で続けて削る。

### 故障と不良の見つけ方 (Troubleshooting)

次の表は、これまでの節の仕組みから導いた切り分けの手順である。

| 症状 | まず疑うもの | 確かめ方 |
|---|---|---|
| 寸法が朝から少しずつずれる | 熱変形 | 暖機後に基準面を測り直し、時間に対するずれを記録する |
| 寸法が加工数とともにずれる | 逃げ面摩耗 | 工具を替えて寸法が戻るかを見る |
| 一定間隔の模様と大きな音 | 再生びびり | 音の振動数を、切れ刃の通過する振動数の整数倍と比べる |
| 回転数を少し変えると模様が消える | 再生びびり | 突き出しを短くするか、安定な回転数を選ぶ |
| 深い側面が傾く | 工具のたわみ | 切込みを変えずにもう一度削り、削れる量を見る |
| 工具がすぐ欠ける | 振動、断続の衝撃、振れ | 振れを測り、切れ刃ごとの摩耗を比べる |
| 5 軸で面のつなぎ目に段差 | 回転軸の位置と傾き、熱変形 | 回転軸の中心を測り直す |
| 5 軸で局所的な傷や送りの低下 | 特異点、解の切替え | その区間の回転軸の角度と速度を見る |

## 安全・セキュリティ考察 (Safety & Security Considerations)

ここで挙げる規制は要点だけである。適用するときは、最新の法令を調べ、所轄の労働基準監督署に確認する必要がある。

### 巻き込まれ (Entanglement)

回転する工具、工作物、主軸は、衣服や手袋を巻き込む。労働安全衛生規則は次の措置を求めている。

- 回転する刃物に手を巻き込まれるおそれがある作業では、手袋を使わせない（第 111 条）[^anei-101]。
- 頭髪や被服が巻き込まれるおそれがある作業では、適当な作業帽や作業服を着用させる（第 110 条）[^anei-101]。
- 掃除、検査、修理、調整などで危険があるときは機械を止め、起動装置に錠をかけるなどの措置を取る（第 107 条）。刃部の掃除や取替えにも同様の規定がある（第 108 条）[^anei-101]。
- 立旋盤やタレット旋盤などから突き出して回る加工物には、覆いや囲いを設ける（第 113 条）[^anei-112]。

栃木労働局の資料は、ボール盤で穴をあけながらハケで切りくずを取り除こうとして、軍手がドリルに巻き込まれた例を挙げている[^tochigi]。用具を使っていても、手袋をしたまま回転中の工具に手を近づければ事故になる。

### 飛来と防護 (Ejection & Guarding)

切削では、切りくず、折れた工具、外れた工作物が飛ぶ。規則は、切削屑や加工物の飛来による危険があるときに、覆いや囲いを設けることを求めている（第 105 条、第 106 条）[^anei-101]。マシニングセンタの設計については、ISO 16090-1:2022 が安全要求を定めている。同規格は 2026-07 時点で改訂の手続きに入っている[^iso16090]。

窓の材料は劣化する。ドイツ法定災害保険 (DGUV) の資料によれば、ポリカーボネートの窓は切削油剤や不適切な洗浄剤で脆くなり、その変化は外からは見えないことが多い。ひび、傷、油剤の侵入があれば直ちに交換する。囲いの保護は完全ではないので、作業者は飛来の経路から外れて立つ[^dguv]。

5 軸機では、テーブルごと工作物が傾き、工具と主軸頭も向きを変える。3 軸機より干渉の形が複雑になるので、加工の前に、ホルダ、主軸頭、治具を含めた模型で経路を検証する。

### 切削油剤と火災 (Fluids & Fire)

米国の NIOSH は、切削油剤のミストについて、総粒子で 0.5 mg/m³、胸部に達する粒子で 0.4 mg/m³ を推奨ばく露限界としている。健康影響には、皮膚炎、せき、ぜんそく、過敏性肺炎があり、限界を下回るばく露でも影響が出ることがある[^niosh]。これは米国の推奨値であり、日本の規制値ではない。

マグネシウムの切りくずは燃えやすい。総務省消防庁の安全対策マニュアル（案）は、次の点を挙げている[^fdma]。

- 針状や薄片状の切りくずは着火しやすい。
- 溶けた部分は水や水蒸気と激しく反応するため、注水は原則として禁止である。
- 水溶性の切削油剤が付いた切りくずは、水分と反応して水素を出す。ふた付きの鋼製容器にガス抜き口を設け、密閉を避けて保管する。

同じ資料には、湿った切りくずを密閉したドラム缶に保管し、水素で内圧が上がって爆発した例と、旋盤の非常停止で切削油剤の供給が止まり、惰性の回転で発火した例が載っている[^fdma]。非常停止をすれば必ず安全になるとは限らない。

### NC 機械のセキュリティ (CNC Security)

切削加工では、工具の補正値が寸法と安全の両方を左右する。Trend Micro は、4 社（Haas、Okuma、Heidenhain、Fanuc）の NC 装置を調べ、補正値の改ざんで起こりうることを示した[^trendmicro]。不良品と損傷は実験の結果、停止は想定例である。

- **不良品**: 摩耗の補正値を書き換えると、深さ 5.05 mm の予定の彫り込みが 4.80 mm になった。小さなずれなので、検査をすり抜けるおそれがある。
- **損傷**: 摩耗の補正値を −10 mm にすると、工具が工作物に衝突した（試験では 3D プリンタで作った工具を使った）。
- **停止**: 補正値を工具の長さより大きくすると、工具が工作物に届かず、空中を削る。

同社の対策は、通信の監視、ネットワークの分割、更新の適用、メーカーの指針に沿った設定である[^trendmicro]。これに加えて、本稿の分析からは次の対策が考えられる。

- 補正値に許容範囲を設け、範囲を超える変更には確認を求める。
- 機上の測定値と補正値の履歴を NC 装置の外にも残し、照合できるようにする。
- 5 軸機では、回転軸の中心位置の設定値も同じように守る。この値がずれると、姿勢を変えるたびに誤差が出る。
- ドアのインターロックや非常停止は、NC のプログラムやネットワークから書き換えられないようにする。

制御系の一般論は [`plant-control-scada-security.md`](../energy/plant-control-scada-security.md) を参照。

## 結論 (Conclusions)

切削加工の能率と精度は、一つの要因では決まらない。速度を上げれば工具寿命が、切込みを増やせばびびりが、時間をかければ熱変形が限界になる。改善するには、いまの限界がどれなのかを先に見分ける必要がある。

1. **速度は工具寿命だけでなく、費用で決める。** 寿命を延ばすほどよいわけではない。工具の交換時間と費用、機械の時間あたりの費用から、狙う寿命を計算できる。
2. **びびりには、まず突き出しと回転数で対処する。** 剛性は突き出しの 3 乗に反比例する。高速側では、回転数を選ぶことで切込みを増やせる場合がある。
3. **熱と幾何誤差は、機械が指令どおり動いていても残る。** どこで位置を測っているかを知り、暖まった状態で測って補正する。
4. **5 軸加工の利点は、短い工具と少ない取付け回数にある。** 引き換えに、特異点、回転軸の誤差、干渉の検証が必要になる。割出しで足りる形状に、同時 5 軸を使う必要はない。

本稿には限界もある。安定限界の計算例は 1 自由度の線形モデルで、実際の工具と主軸は複数の振動の形をもつ。工具寿命の指数は、出典によって材料と試験条件が違う。熱変形とリンク誤差の割合は、特定の機械や専門家の見積もりに基づく。これらの数値は、自分の機械で測るまでの目安として使うべきである。

## 参考文献 (References)

### 切削の力学と工具寿命 (Mechanics & Tool Life)

[^mit2004-7]: [MIT 2.008 Design and Manufacturing II, Cutting I (Spring 2004)](https://ocw.mit.edu/courses/2-008-design-and-manufacturing-ii-spring-2004/8e03b9cba8d4eaabd65df8e8baae93a7_07cutting_1_6_f.pdf) — Accessed: 2026-12-26. Merchant の式と、比切削エネルギーの表。

[^mit2004-8]: [MIT 2.008 Design and Manufacturing II, Cutting II (Spring 2004)](https://ocw.mit.edu/courses/2-008-design-and-manufacturing-ii-spring-2004/0251504d88dc4cdf3cab815aececaf3e_08cutting_2_6_f.pdf) — Accessed: 2026-12-26. セラミックスの Taylor 指数。

[^mit2025]: [MIT 2.008 Design and Manufacturing II, Lecture 05: Metal Cutting I (Spring 2025)](https://ocw.mit.edu/courses/2-008-design-and-manufacturing-ii-spring-2025/mit2_008_s25_lec05.pdf) — Accessed: 2026-12-26. 動力の内訳。

[^akbar]: Akbar, F., Mativenga, P. T., & Sheikh, M. A. (2010). Prediction of heat partition in metal cutting: A state-of-the-art review of conventional to high-speed machining. In J. P. Davim (Ed.), *Metal Cutting: Research Advances* (pp. 23–75). Nova Science Publishers. — [マンチェスター大学の書誌ページ](https://research.manchester.ac.uk/en/publications/prediction-of-heat-partition-in-metal-cutting-a-state-of-the-art-/)の要旨で確認した。Accessed: 2026-12-26.

[^ksu]: [Tool Wear and Tool Life (講義資料), King Saud University](https://faculty.ksu.edu.sa/sites/default/files/lecture-02-part-2-tool_wear_and_tool_life.pdf) — Accessed: 2026-12-26.

[^johansson]: Johansson, D. (2019). *Tool Life and Cutting Data Modelling in Metal Cutting: Testing, Modelling and Cost Performance* (Doctoral thesis). Lund University. https://lup.lub.lu.se/search/files/64577539/Daniel_Johansson_Tool_Life_and_Cutting_Data_Modelling_KAPPAN.pdf — Accessed: 2026-12-26.

[^daicu]: Daicu, R., & Oancea, G. (2022). Methodology for Measuring the Cutting Inserts Wear. *Symmetry*, 14(3), 469. https://doi.org/10.3390/sym14030469 — 寿命の基準は、同論文が先行研究を引いて示した値。

[^iso3685]: [ISO 3685:1993 Tool-life testing with single-point turning tools (プレビュー)](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+3685-1993.pdf) — Accessed: 2026-12-26. 序文と目次だけを確認した。

[^saketi]: Saketi, S., Odelros, S., Östby, J., & Olsson, M. (2019). Experimental Study of Wear Mechanisms of Cemented Carbide in the Turning of Ti6Al4V. *Materials*, 12(17), 2822. https://doi.org/10.3390/ma12172822

[^karandikar]: Karandikar, J. M., Schmitz, T. L., & Abbas, A. E. (2012). Spindle speed selection for tool life testing using Bayesian inference. *Journal of Manufacturing Systems*. https://mtrc.utk.edu/wp-content/uploads/sites/45/2019/09/spindle_speed_tool_life.pdf — Accessed: 2026-12-26. `n` の値は、同論文が Stephenson & Agapiou と Kronenberg から引いたもの。

[^basrah]: [Optimizing Cutting Speed (講義資料), University of Basrah](https://faculty.uobasrah.edu.iq/uploads/teaching/1667379885.pdf) — Accessed: 2026-12-26. 費用最小と生産量最大の式、高速度鋼の計算例。

### びびり振動 (Chatter)

[^altintas2020]: Altintas, Y., Stepan, G., Budak, E., Schmitz, T., & Kilic, Z. M. (2020). Chatter Stability of Machining Operations. *Journal of Manufacturing Science and Engineering*, 142(11), 110801. https://doi.org/10.1115/1.4047391

[^altintas2008]: Altintas, Y., Stepan, G., Merdol, D., & Dombovari, Z. (2008). Chatter stability of milling in frequency and discrete time domain. *CIRP Journal of Manufacturing Science and Technology*, 1(1), 35–44. https://www.mm.bme.hu/~stepan/mm/journal2008/altintas_stepan_merdol_dombovari_CIRP.pdf — Accessed: 2026-12-26.

[^altintas1995]: Altintaş, Y., & Budak, E. (1995). Analytical Prediction of Stability Lobes in Milling. *CIRP Annals*, 44(1), 357–362. — 原論文は未確認。書誌は 2020 年の総説[^altintas2020]の文献一覧で、方法の内容は著者らの 2008 年の論文[^altintas2008]で確認した。

[^tyler]: Tyler, C., & Schmitz, T. L. [Process Damping Identification for Multiple Degree of Freedom Turning Operations](https://mtrc.utk.edu/wp-content/uploads/sites/45/2019/09/tyler_pd.pdf) — Accessed: 2026-12-26. 安定限界と回転数の式。

[^urbikain]: Urbikain, G., Olvera, D., López de Lacalle, L. N., Beranoagirre, A., & Elías-Zuñiga, A. (2019). Prediction Methods and Experimental Techniques for Chatter Avoidance in Turning Systems: A Review. *Applied Sciences*, 9(21), 4718. https://doi.org/10.3390/app9214718

[^budak2003]: Budak, E. (2003). An analytical design method for milling cutters with nonconstant pitch to increase stability, part 2: Application. *Journal of Manufacturing Science and Engineering*, 125(1), 35–38. https://doi.org/10.1115/1.1536656 — 要旨で確認した。

[^song]: Song, Q., Ai, X., & Zhao, J. (2011). Design for variable pitch end mills with high milling stability. *The International Journal of Advanced Manufacturing Technology*, 55, 891–903. https://doi.org/10.1007/s00170-010-3147-8 — 要旨で確認した。

### 機械の構造と熱 (Structure & Thermal Errors)

[^kepczak]: Kępczak, N., & Pawłowski, W. (2013). Application of Mineral Casting for Machine Tools Beds. *Mechanics and Mechanical Engineering*, 17(4), 285–289. https://core.ac.uk/download/130677089.pdf — Accessed: 2026-12-26.

[^piratelli]: Piratelli-Filho, A., & Levy-Neto, F. (2010). Behavior of granite-epoxy composite beams subjected to mechanical vibrations. *Materials Research*, 13(4). https://doi.org/10.1590/S1516-14392010000400012

[^lang]: Lang, S., Zimmermann, N., Mayr, J., Bambach, M., & Wegener, K. (2022). [Influences of metalworking fluid on the thermal errors of a 4-axis thermal test piece](https://www.research-collection.ethz.ch/server/api/core/bitstreams/7a83c00d-c8b4-43e6-8645-5c0e29b512ae/content). SIG Meeting on Thermal Issues, ETH Zurich — Accessed: 2026-12-26. 75 % という値は、Mayr ほか (2012) の総説 (https://doi.org/10.1016/j.cirp.2012.05.008) からの引用。

[^bryan1967]: [International Status of Thermal Error Research, UCRL-50285 (1967), NIST Engineering Metrology Toolbox 掲載](https://emtoolbox.nist.gov/Publications/UCRL-1967-50285-InternationalStatusofThermalErrorResearch.pdf) — Accessed: 2026-12-26. 40〜70 % は、同報告が載せた Peklenik の見解。

[^heidenhain]: [Technical Information: Accuracy of Feed Axes, HEIDENHAIN](https://www.heidenhain.us/wp-content/uploads/2022/07/TI_Accuracy_of_Feed_Axes_ID394843_en.pdf) — Accessed: 2026-12-26. メーカー資料。

### 5 軸加工 (Five-Axis Machining)

[^andolfatto]: Andolfatto, L., Lavernhe, S., & Mayer, J. R. R. (2011). [Evaluation of servo, geometric and dynamic error sources on five axis high-speed machine tool](https://arxiv.org/pdf/1107.3541). arXiv:1107.3541 — Accessed: 2026-12-26.

[^cripps]: Cripps, R. J., Cross, B., Hunt, M., & Mullineux, G. (2017). Singularities in five-axis machining: Cause, effect and avoidance. *International Journal of Machine Tools and Manufacture*, 116, 40–51. https://core.ac.uk/download/161917331.pdf — Accessed: 2026-12-26.

[^chu]: Chu, A.-M., Nguyen, V.-C., Le, C.-H., Gao, J., Packianather, M., & Soe, S. (2025). Dynamic modelling for the family of 5-axis CNC milling machines with application to feed-rate optimization. *Engineering Science and Technology, an International Journal*, 65, 102015. https://uwe-repository.worktribe.com/OutputFile/13970683 — Accessed: 2026-12-26. 回転軸の配置による分類。

[^oyama]: Oyama, C., Ibaraki, S., & Otsubo, H. (2010). [Measurement and compensation of motion errors on 5-axis machine tool by R-test](https://mecdes.hiroshima-u.ac.jp/~ibaraki.h0523/pubs/papers/cirphpc10_oyama.pdf). Proceedings of the 4th CIRP International Conference on High Performance Cutting — Accessed: 2026-12-26.

[^ibaraki2010]: Ibaraki, S., Iritani, T., & Matsushita, T. (2010). [Error Calibration on Five-axis Machine Tools by on-the-machine Measurement of Artifacts using a Touch-trigger Probe](https://mecdes.hiroshima-u.ac.jp/~ibaraki.h0523/pubs/papers/cirphpc10_ibaraki.pdf). Proceedings of the 4th CIRP International Conference on High Performance Cutting — Accessed: 2026-12-26.

[^li2021]: Li, Q., Ibaraki, S., & Wang, W. (2021). Proposal of a machining test to evaluate dynamic synchronization error of rotary and linear axes with reversal of rotation direction. *Journal of Manufacturing Science and Engineering*, 144(4), 041002. https://doi.org/10.1115/1.4052157 — 著者最終稿 https://ir.lib.hiroshima-u.ac.jp/52318/files/42064 — Accessed: 2026-12-26.

[^iso10791]: [ISO 10791-7:2020 Test conditions for machining centres — Part 7: Accuracy of finished test pieces, ISO](https://www.iso.org/standard/73814.html) — Accessed: 2026-12-26. 書誌ページだけを確認した。

[^mms101]: [Machining 101: What is Five-Axis Machining?, Modern Machine Shop](https://mmsonline.com/articles/machining-101-what-is-five-axis-machining) — Accessed: 2026-12-26. 業界誌。

[^mmscase]: [Five-Axis Machining Expands Its Range, Modern Machine Shop](https://mmsonline.com/articles/the-case-for-five-axis-machining) — Accessed: 2026-12-26. 業界誌。

### 安全・規制・セキュリティ (Safety, Regulation & Security)

[^anei-101]: [労働安全衛生規則 第 101 条〜第 111 条, 労働新聞社](https://www.rodo.co.jp/laws/117053/) — Accessed: 2026-12-26.

[^anei-112]: [労働安全衛生規則 第 112 条〜第 121 条, 労働新聞社](https://www.rodo.co.jp/laws/117054/) — Accessed: 2026-12-26.

[^tochigi]: [はさまれ・巻き込まれ災害の防止 (2020-01), 栃木労働局](https://jsite.mhlw.go.jp/tochigi-roudoukyoku/content/contents/hasamare.pdf) — Accessed: 2026-12-26.

[^iso16090]: [ISO 16090-1:2022 Machine tools safety — Machining centres, milling machines, transfer machines — Part 1: Safety requirements, ISO](https://www.iso.org/standard/81558.html) — Accessed: 2026-12-26. 書誌ページだけを確認した。

[^dguv]: [Protective vision panels at metalworking machine tools (FBHM-040, 2023-10-10), DGUV](https://publikationen.dguv.de/widgets/pdf/download/article/4810) — Accessed: 2026-12-26.

[^niosh]: [Preventing Health Hazards from Metal Working Fluids, NIOSH](https://www.cdc.gov/niosh/bulletin/2008/metal-working-fluids.html) — Accessed: 2026-12-26.

[^fdma]: [マグネシウム等の安全対策マニュアル（案）(2016-03), 総務省消防庁危険物保安室](https://www.fdma.go.jp/singi_kento/kento/items/kento190_08_shiryo1-5.pdf) — Accessed: 2026-12-26.

[^trendmicro]: [Uncovering Security Blind Spots in CNC Machines, Trend Micro (2022-10-24)](https://www.trendmicro.com/en/research/22/j/uncovering-security-blind-spots-in-cnc-machines.html) — Accessed: 2026-12-26.

### 関連文書 (Related Documents in Daedalus)

- [`sheet-metal-fabrication.md`](sheet-metal-fabrication.md) — 板を切り、曲げ、接合する加工。NC 機械のセキュリティも扱う。
- [`../motors/electric-motor-drives.md`](../motors/electric-motor-drives.md) — 主軸と送り軸を動かすモータと駆動装置。
- [`../robotics/kinematics-dynamics.md`](../robotics/kinematics-dynamics.md) — 逆運動学と特異点。
- [`../energy/plant-control-scada-security.md`](../energy/plant-control-scada-security.md) — 制御システムのセキュリティ。
- [`../../foundations/physics/classical-mechanics/newton-laws-oscillations.md`](../../foundations/physics/classical-mechanics/newton-laws-oscillations.md) — 減衰振動と共振。
- [`../../foundations/control-theory/frequency-response-stability-margins.md`](../../foundations/control-theory/frequency-response-stability-margins.md) — 周波数応答、ナイキストの安定判別、むだ時間。
