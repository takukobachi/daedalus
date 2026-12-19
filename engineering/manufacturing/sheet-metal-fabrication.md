# 板金加工 (Sheet Metal Fabrication)

## 概要 (Overview)

板金加工 (sheet metal fabrication) は、平らな金属板を切り、曲げ、接合して立体の部品や筐体を作る加工である。制御盤や装置の外装、ブラケット、カバー、架台などがこの方法で作られる。削って形を出す切削加工と違い、板厚をほぼ保ったまま形を変えるので、軽くて大きな箱形の部品を少ない材料で作れる。

本稿は工場で行う板金加工を、工程と加工機械の両面から分析する。専用金型を作らずに汎用機で加工する**精密板金**を中心に扱い、厚板を扱う**製缶**と専用金型で量産する**プレス加工**は比較のために取り上げる。建物の屋根や外壁を施工する建築板金と、車体を修理する自動車板金は対象外とする。

扱う内容は、(1) 工程の全体像と加工方式の選び方、(2) レーザーとパンチによる切断、(3) プレスブレーキによる曲げ、(4) 溶接と歪み、(5) CAD/CAM・NC・自動化、(6) 安全とセキュリティである。モータとサーボ駆動は [`electric-motor-drives.md`](../motors/electric-motor-drives.md)、ロボットの機構と制御は [`robotics-fundamentals.md`](../robotics/robotics-fundamentals.md) に譲る。

## 方法論 (Methodology)

- **誤差が次の工程にどう伝わるかを、工程の順に調べる。** 切断、曲げ、溶接のそれぞれについて、形が決まる物理と、次の工程に残る誤差を整理する。
- **簡単な力学モデルで桁をつかむ。** 曲げ荷重、展開長、スプリングバックは手計算できる式で示す。これらは見積もりと傾向の理解に使うもので、実際の加工条件は機械と金型のメーカーの資料や試し曲げで決める。
- **典拠を使い分ける。** 加工原理は教科書、査読論文、TWI（英国の溶接・接合の研究機関）の技術資料に、日本の規制は厚生労働省の資料と法令に依拠する。機械メーカーの資料は自社製品の仕様を示すものとして扱い、性能の優劣を示す根拠にはしない。
- **時点と試算を明示する。** 規制と製品の情報は 2026-12-20 時点のものである。「試算」と記した数値は、仮定した材料定数を式に入れた結果であり、測定値ではない。

## 発見事項 (Findings)

1. **精密板金とプレス加工を分けるのは、主に数量である。** プレス加工は専用金型の費用を数量で回収する。精密板金は汎用の金型とレーザーを使うため初期費用が小さいが、1 個あたりの加工時間は長い。境目は金型費と単価差から計算でき、決まった個数があるわけではない。

2. **ファイバーレーザーの優位は板厚によって変わる。** TWI は、同じ出力なら薄板ではファイバーレーザーが速く、5 mm を超えると CO₂ レーザーのほうが速いとする[^twi-cutting]。一方、TWI が波長の近いディスクレーザーで行った試験では、0.6 mm のステンレスはディスクレーザーのほうが速く滑らかに切れ、3 mm と 6 mm では同じ速度でも CO₂ レーザーのほうが切断面が滑らかだった[^twi-disc]。優劣は板厚だけでなく、求める切断面によっても変わる。

3. **曲げ荷重は板厚の 2 乗に比例し、型の溝幅に反比例する。** 溝幅を広げれば荷重は減るが、内側の曲げ半径が大きくなり、曲げられる最小のフランジも長くなる。溝幅を選ぶと、荷重、半径、最小のフランジ長の 3 つが同時に決まる。

4. **曲げ角度の誤差は材料のばらつきからも生じる。** 除荷後に角度が戻るスプリングバックは、降伏応力、ヤング率、板厚、曲げ半径に左右される[^jaes-springback]。同じ図面と機械でも、材料のロットが変われば角度が変わりうる。曲げ中に角度を測って補正する機能が製品化されているのは、このためである[^trumpf-7000][^trumpf-8000]。

5. **展開図の寸法は材料だけでなく曲げ方によっても変わる。** 展開長の計算に使う K 係数は、材料、半径と板厚の比、曲げ方式で変わる[^metu-k]。設計者が使った係数と工場の実際の値が違えば、正しく切った板でも曲げた後の寸法が合わない。

6. **溶接の歪みは後から直すより、設計と段取りで減らすほうがよい。** 溶接部は凝固と冷却で縮み、板を反らせたり座屈させたりする[^twi-distortion]。溶接量、順序、拘束の方法を先に決めておけば、歪み取りと仕上げの手間を減らせる。

7. **ハンドヘルドのレーザー溶接機は手軽に扱えるが、危険は大きい。** 光源は最も危険なクラス 4 のレーザーである[^lightweld]。また日本の溶接ヒューム規制のうち「金属アーク溶接等作業」の規定は、レーザーを熱源とする溶接を対象に含まない[^mhlw-0422]。ただし、規定の対象外だからといってヒュームが無害なわけではない。

## アーキテクチャ (Architecture)

### 工程の全体像 (Process Flow)

```mermaid
flowchart LR
    DWG["図面 / 3D CAD"] --> UNF["展開<br/>曲げの伸びを補正"]
    UNF --> NEST["ネスティング<br/>板取りと切断経路"]
    NEST --> CUT["切断・穴あけ<br/>レーザー / パンチ"]
    CUT --> DEB["バリ取り<br/>タップ・皿もみ"]
    DEB --> BEND["曲げ<br/>プレスブレーキ"]
    BEND --> JOIN["接合<br/>溶接 / 圧入 / リベット"]
    JOIN --> FIN["仕上げ<br/>歪み取り・研磨"]
    FIN --> SURF["表面処理<br/>塗装・めっき"]
    SURF --> INSP["検査・組立"]
    BEND -.->|"実測した伸び・角度"| UNF
    JOIN -.->|"歪みの実績"| BEND
```

凡例: 実線は物とデータの流れ、点線は実績を前の工程の計算や条件に戻す流れを表す。

切断は平面上の加工なので自動化しやすい。曲げから先は、部品が立体になって持ち方や工具との干渉が問題になり、溶接では熱による変形も加わる。したがって、切断機だけを速くすると、曲げや溶接の前に仕掛品がたまりやすい。工場全体の生産量を決めるのは、最も遅い工程である。

### 加工方式の比較 (Process Families)

| 方式 | 主な対象 | 形を決めるもの | 初期費用 | 向く数量 |
|---|---|---|---|---|
| 精密板金 | 薄板の筐体、カバー、ブラケット | NC プログラムと汎用金型 | 小 | 試作から中量 |
| 製缶 | 厚板と形鋼の架台、タンク | 溶接の治具と順序 | 小 | 一品から少量 |
| プレス加工 | 自動車や家電の量産部品 | 専用金型 | 大 | 大量 |

精密板金と製缶の境目を板厚で定めた公的な基準は、今回の調査では確認できなかった。日本標準産業分類では、他の事業所のために金属板の加工（溶接や折り曲げを含む）と組立てを行う事業所は「製缶板金業」(2446) に分類され[^estat-2446]、「金属プレス製品製造業」(2452) とは別の区分になる[^estat-2452]。

精密板金とプレス加工の損益分岐点は、次の式で見積もれる。

`N* = C_die / (c_sheet − c_press)`

`C_die` は専用金型の費用、`c_sheet` と `c_press` はそれぞれの方式での 1 個あたりの費用である。仮に金型が 60 万円、単価が 300 円と 60 円なら、`N*` は 2,500 個になる（試算）。設計変更が見込まれる場合は、金型の作り直しの費用も `C_die` に含めて考える。

### プレスブレーキの構成 (Press Brake)

プレスブレーキ (press brake) は上型（パンチ）と下型（V 溝のダイ）で板を挟み、直線状に曲げる機械である。日本では「ベンダー」や「ベンディングマシン」とも呼ぶ。

```mermaid
flowchart TB
    NC["NC 装置<br/>曲げ順・目標角度"] --> DRV["駆動<br/>油圧 / 電動サーボ / ハイブリッド"]
    DRV --> RAM["ラム (スライド)"]
    RAM --> PUN["パンチ (上型)"]
    PUN --> WP["板材"]
    WP --> DIE["V ダイ (下型)"]
    DIE --> BED["ベッド"]
    NC --> BG["バックゲージ<br/>板の突き当て位置"]
    BG --> WP
    NC --> CRN["クラウニング<br/>たわみの補正"]
    CRN --> BED
    WP -.->|"角度の実測"| NC
    SAFE["安全装置"] -.->|"停止"| DRV
```

凡例: 実線は指令と力の伝わり、点線は計測と安全停止の信号を表す。

- **ラム**: 下死点の位置が曲げ角度を決める。
- **バックゲージ**: 板を突き当てる位置を決める。この位置の誤差がそのままフランジの寸法の誤差になる。
- **クラウニング (crowning)**: 長い板を曲げると、ラムとベッドがたわみ、中央の曲げが両端より浅くなる（現場では「角度が甘い」と言う）。このたわみを見込んで、ベッドの側にあらかじめ逆向きの反りを与える。

## 技術詳細 (Technical Details)

### 切断: レーザー (Laser Cutting)

レーザー切断は集光したビームで板を溶かし、同軸のガス噴流で溶融金属を吹き飛ばして溝（カーフ）を作る。アシストガスによって、主に 2 つの方式に分かれる[^twi-cutting]。

| 方式 | ガス | 仕組み | 特徴 |
|---|---|---|---|
| 溶融切断 (fusion cutting) | 窒素など | 溶融金属をガスの力で排出する。ガスは熱を加えない | 切断面が酸化しにくく、ステンレスや塗装・溶接の前工程に向く |
| 酸素切断 (flame cutting) | 酸素 | 鉄の酸化熱がレーザーの熱に加わる | 軟鋼の厚板を切りやすい。切断面に酸化膜が残る |

酸化膜は塗装の密着や溶接の品質に影響するため、後工程で除去するか、はじめから窒素で切るかを選ぶ。

**ファイバーレーザーと CO₂ レーザー。** 加工用ファイバーレーザーの波長は約 1.07 µm[^lightweld]、CO₂ レーザーは 10.6 µm である[^twi-cutting]。ファイバーレーザーは光ファイバーでビームを運べるので、CO₂ レーザーのようなミラーの光路が要らない。TWI によれば、ファイバーレーザーのエネルギー効率は同じ出力の CO₂ レーザーの 2〜3 倍で、銅や真鍮のような反射しやすい金属も切れる[^twi-cutting]。有効吸収率の理論的な検討は Mahrle と Beyer の論文に詳しい[^mahrle]。

速度と切断面を同時に測った比較もある。TWI は 2009 年の論文で、ファイバーレーザーに波長の近いディスクレーザーと CO₂ レーザーを比べた。条件はともに 5 kW、窒素ガスで、材料は AISI 304 ステンレス鋼である[^twi-disc]。

| 板厚 | ディスク: 速度 | CO₂: 速度 | ディスク: 粗さ Rz | CO₂: 粗さ Rz |
|---|---|---|---|---|
| 0.6 mm | 24 m/min | 11 m/min | 5 µm | 9 µm |
| 1.2 mm | 6 m/min | 4.5 m/min | 10 µm | 9 µm |
| 3 mm | 3.6 m/min | 2.8 m/min | 18 µm | 11 µm |
| 6 mm | 3 m/min | 1.8 m/min | 35 µm | 10 µm |

この表は、各条件で最も良い切断面が得られたときの値である。CO₂ 機にあらかじめ登録された条件では、1.2 mm で 8 m/min、3 mm で 4.2 m/min と、ディスクレーザーの表の値を上回っていた[^twi-disc]。3 mm と 6 mm では、CO₂ レーザーの速度をディスクレーザーと同じ 3.6 m/min と 3 m/min に上げても、粗さ Rz は 11 µm と 14 µm にとどまり、ディスクレーザーより滑らかだった[^twi-disc]。この表だけを見て、厚い板でもディスクレーザーが有利だとは言えない。また、これは 2009 年の装置の結果であり、現在の機械の性能を示すものではない。

**代表的な不良。**

| 現象 | 主な原因 | 対処 |
|---|---|---|
| ドロス（下面の付着物） | 溶融金属の排出不足 | 速度、焦点位置、ガス圧の見直し |
| 切り残し | 速度の出しすぎ、レンズの汚れ | 速度を下げる、光学系の点検 |
| 熱による変形、角の溶け | 小さな穴や細い桟への熱の集中 | 切断順の分散、パルス化 |
| 製品の跳ね上がり | 切り離した部品の傾き | ミクロジョイント（微小な切り残し）で保持 |

### 切断: パンチと複合機 (Punching & Combination Machines)

タレットパンチプレスは複数の金型を円盤（タレット）に備え、NC で選んで打ち抜く機械である。同じ形の穴が多い部品に向く。バーリングやルーバーのような**成形**もでき、これはレーザー単体ではできない。レーザー・パンチ複合機は穴と成形をパンチ、外形をレーザーに割り当て、板を載せ替えずに両方を行う。

教科書では打ち抜きに要る力を次のように見積もる[^kalpakjian][^mit-hw4]。

`F ≈ 0.7 · L · t · R_m`

`L` は切り口の全周、`t` は板厚、`R_m` は引張強さである。直径 20 mm の穴を板厚 1.6 mm、`R_m` = 400 MPa の軟鋼に開けるなら、約 28 kN になる（試算）。

パンチとダイのすき間（クリアランス）は、板厚に対する割合で選ぶ。狭すぎると工具の荷重と摩耗が増え、広すぎるとバリやだれが大きくなる。適正値は材質と板厚で変わり、公表値にも幅があるため、金型メーカーの表に従う。

### 曲げ: 方式と荷重 (Bending Methods & Force)

| 方式 | 板と型の接触 | 荷重 | 角度の決まり方 |
|---|---|---|---|
| エアベンド (air bending) | パンチ先端とダイの両肩の 3 か所 | 小 | パンチの押し込み深さ |
| ボトミング (bottoming) | ダイの斜面に板を押し当てる | 中 | 主に型の角度 |
| コイニング (coining) | 板を強く圧縮し、型の形を写す | 大 | 型の角度 |

エアベンドは 1 組の型で深さを変えて多くの角度を作れるため、多品種の加工に向く。その代わり、深さの誤差や材料のばらつきが角度に表れやすい。荷重の目安は、エアベンドを 1 としてボトミングが 5 以上、コイニングが 10 以上とされる[^fab-tonnage]。ただし、同じ専門誌にはボトミングを 1.5〜5 とする表もあり、値には幅がある。

エアベンドの荷重は V 溝の両肩で支えた板の中央を押す 3 点曲げとして見積もれる。幅 `b` の板の断面がすべて降伏したときのモーメントは `σ·b·t²/4`、中央に荷重 `F` がかかる 3 点曲げの最大モーメントは `F·W/4` である。両者を等しいと置くと次の形になる。

`F ≈ k · R_m · b · t² / W`

`W` は V 溝の幅、`k` は加工硬化や摩擦などをまとめた補正係数である。教科書の最大曲げ荷重の式は `k` = 1 にあたる[^kalpakjian][^mit-hw4]。米国の現場で使われる式 `575·t²/W`（引張強さ 60,000 psi の鋼、1 フィートあたりの米トン、寸法はインチ）[^fab-tonnage]を同じ形に直すと、`k ≈ 1.6` に相当する。同じ条件でも見積もりが 6 割違うので、低いほうの値で機械を選ばず、実際の荷重は機械と金型のメーカーの荷重表で確かめる。鋼材メーカーの SSAB も、溝幅を広げるかパンチ半径を小さくすると荷重が下がるとする。同社によれば、荷重は通常、曲げの開き角が 120° のときに最大になる[^ssab]。

`R_m` = 400 MPa の軟鋼を長さ 1 m 曲げるときの試算を示す。

| 板厚 `t` | 溝幅 `W` | `k` = 1 | `k` = 1.6 |
|---|---|---|---|
| 1.6 mm | 12 mm | 約 85 kN | 約 137 kN |
| 3.2 mm | 25 mm | 約 164 kN | 約 262 kN |

軟鋼では、溝幅は板厚の 8 倍を目安にすることが多い。軟鋼のエアベンドでは、内側の曲げ半径はパンチの先端よりも溝幅に左右され、溝幅の 15〜17 % になる[^fab-sharp]。溝幅 12 mm なら半径は約 2 mm である。高張力鋼では、より広い溝と大きな半径が要る。

**荷重以外の限界。** 機械の総能力に収まっていても、短い型に荷重を集中させると、型の許容荷重（単位長さあたり）を超えることがある。フランジが短すぎると、板がダイの肩から落ちて曲げられない。曲げ線に近い穴は曲げに引かれて変形する。

### 曲げ: 展開長 (Flat Pattern)

曲げると、板の外側は伸び、内側は縮む。その間に、長さが変わらない中立面がある。内面から中立面までの距離を板厚で割った値を **K 係数 (K-factor)** と呼ぶ。曲げ部の展開長（bend allowance, `BA`）は、中立面に沿った弧の長さになる。

`BA = β · (R + K·t)`

`β` は曲げた角度（ラジアン。平板を 0 とする）、`R` は内側の曲げ半径である。部品の外側寸法 `A`、`B` から展開長 `L` を求めるときは、外側寸法の合計から差し引く量（bend deduction, `BD`）を使う。

`BD = 2·(R + t)·tan(β/2) − BA`、`L = A + B − BD`（`β` が 90° 以下で、`A` と `B` を外面の延長線の交点から測る場合）

K 係数の一般的な値として、トルコの中東工科大学 (METU) の講義資料はエアベンドについて次の表を載せている[^metu-k]。

| 半径と板厚の関係 | 軟らかい材料 | 中程度の材料 | 硬い材料 |
|---|---|---|---|
| `R ≤ t` | 0.33 | 0.38 | 0.40 |
| `t < R ≤ 3t` | 0.40 | 0.43 | 0.45 |
| `R > 3t` | 0.50 | 0.50 | 0.50 |

計算例として、`t` = 1.6 mm、`R` = 1.6 mm、90° 曲げ、外側寸法 50 mm と 30 mm の L 形を考える。`K` = 0.38 なら `BA` = 3.47 mm、`BD` = 2.93 mm で、展開長は 77.07 mm になる。`K` を 0.33 から 0.45 まで動かすと、展開長は約 0.30 mm 変わる（試算）。1 か所では小さくても、4 か所曲げる箱では合計が約 1.2 mm になる。このため工場では自社の機械と型で試し曲げをして、材料と板厚ごとに補正値を決めておく。

### 曲げ: スプリングバック (Springback)

パンチを戻すと、弾性変形の分だけ板が元に戻ろうとし、角度が開く。弾完全塑性体を仮定した Gardiner の式は、加工中の半径 `R_i` と除荷後の半径 `R_f` を次のように結びつける[^jaes-springback]。

`R_i / R_f = 4x³ − 3x + 1`、`x = R_i·σ_y / (E·t)`

`σ_y` は降伏応力、`E` はヤング率である。曲げ部の弧の長さが変わらないとすると、曲げた角度も同じ比で小さくなる。90° 曲げの戻り量を試算すると次のとおりである。

| 材料（仮定した `σ_y`、`E`） | `R_i/t` | `x` | 90° での戻り |
|---|---|---|---|
| 軟鋼（250 MPa、206 GPa） | 1.5 | 0.0018 | 約 0.5° |
| 軟鋼（同上） | 10 | 0.0121 | 約 3.3° |
| SUS304（290 MPa、193 GPa） | 1.5 | 0.0023 | 約 0.6° |
| 高張力鋼（700 MPa、206 GPa） | 3 | 0.0102 | 約 2.8° |

この式は加工硬化を考慮しないので、第一近似にとどまる[^jaes-springback]。とくに SUS304 のように加工硬化の大きい材料では、実際の戻りは表より大きくなると考えるべきである。傾向ははっきりしていて、**強い材料、薄い板、大きい半径ほど戻りが大きい**。

対処には 3 つの方法がある。

1. **過曲げ (overbending)**: 戻りを見込んで深く曲げる。エアベンドでの基本となる。
2. **ボトミングやコイニング**: 大きな荷重で塑性変形を増やし、戻りを減らす。型と機械の負担は増える。
3. **角度の実測と補正**: 加工中に角度を測り、ラムの位置を補正する。

角度の誤差は、フランジが長いほど位置の誤差として大きく表れる。長さ 100 mm のフランジでは、0.5° の誤差で先端が約 0.9 mm ずれる（試算）。図面で厳しい寸法を指示するときは、曲げをまたがない寸法にするか、組付けの穴を長穴にすると作りやすい。

### 曲げ: 割れと曲げ順 (Cracking & Sequence)

曲げ半径が小さすぎると、外側の伸びが材料の限界を超えて割れる。圧延方向と平行な曲げ線は割れやすいので、展開図の板取りでは圧延方向も考慮する。バリのある面を内側に向けると、外側の引張面で割れの起点になるのを避けられる。

複数の曲げがある部品では、順序を誤ると、途中の形が金型や機械に当たって次の曲げができない。`n` か所の曲げの順序は最大 `n!` 通りあり、8 か所で 40,320 通り、12 か所で約 4.8 億通りになる。自動工程計画の研究は、展開、曲げ順、型の選択、干渉の検査を一体の問題として扱っている[^duflou]。

途中の形は「どの曲げが済んだか」の集合だけで決まると仮定すれば、順列をすべて調べなくても済む。次の擬似コードは本稿の説明用に単純化した動的計画法である。

```text
# Purpose: find a feasible bend order with minimum handling cost.
# Assumptions: the intermediate shape depends only on the SET of finished bends;
#              each bend is formed in one stroke; tools are already chosen.
# Complexity: O(2^n * n^2) transitions and O(2^n * n) collision checks.
best[(empty set, none)] = 0
for S in subsets of bends, by increasing size:
    for b in bends not in S:
        if collides(shape(S), b):            # part vs. punch, die, machine, gauge
            continue
        for last in (S, or none if S is empty):
            cost = best[(S, last)] + handling(last, b)   # flip, rotate, tool change
            best[(S + {b}, b)] = min(best[(S + {b}, b)], cost)
return the cheapest path to the set of all bends, or "infeasible"
```

未登録の `best` は無限大とみなす。`n` = 12 なら部分集合は 4,096 個なので、総当たりより大幅に少ない。解がなければ、部品を分割して溶接する、逃げのある型を使うなど、設計や型を見直す。計算量の考え方は [`computational-complexity.md`](../../foundations/mathematics/discrete-logic/computational-complexity.md) を参照。

### 接合: 溶接の使い分け (Joining)

| 方式 | 仕組み | 板金での使いどころ | 注意点 |
|---|---|---|---|
| TIG | 溶けないタングステン電極と母材の間にアークを出し、必要なら溶加棒を別に加える[^twi-tig] | 薄板、ステンレスやアルミ、外観を重視する部分 | 速度が遅く、技能が要る |
| MIG/MAG（半自動） | 連続して送るワイヤが電極と溶加材を兼ねる[^twi-mig] | 架台、厚めの鋼板、長い溶接線 | スパッタと入熱による歪み |
| 抵抗スポット溶接 | 重ねた板を銅合金の電極で挟み、電気抵抗の発熱で内部を溶かす[^twi-spot] | 薄板の重ね継手、量産 | 重ね代と、両側から電極が入る空間が要る |
| ファイバーレーザー溶接 | 集光したビームで細く溶かす | 薄板の外観部、歪みを抑えたい部分 | 継手のすき間の管理と、レーザーの安全対策 |

- **TIG**: アルミでは表面の酸化膜を除く作用を得るために交流を使う[^twi-tig]。
- **MIG と MAG**: 両者の違いはシールドガスにある。不活性ガスだけを使うのが MIG、炭酸ガスや酸素などの活性ガスを含むものが MAG で、MAG は主に鋼に使う[^twi-migmag]。低い電流では、溶滴が溶融池に触れて移る短絡移行やパルスが使われ、スプレー移行には大きな電流が要る[^twi-mig]。
- **スポット溶接**: 発熱量は `Q = I²·R·t` で表される（ここでの `t` は通電時間）[^twi-spot]。既に溶接した点が近いと電流の一部がそちらへ流れ、新しい点の発熱が足りなくなる（分流）。打点の間隔に下限があるのはこのためである。

溶接のほかに、圧入ナットやスタッド、リベット、ねじも使われる。熱による歪みがなく、塗装後や異種材料の接合にも使える。

### 溶接歪み (Distortion)

溶接部は局所的に加熱され、周囲の冷たい母材に拘束されながら膨張し、塑性変形する。冷えると縮み、変形が残る。TWI は歪みを、縦収縮、横収縮、角変形、曲がり・皿状の変形、座屈、ねじれの 6 つに分類している[^twi-distortion]。薄板ではとくに、面が波打つ座屈が問題になる。

ステンレス鋼は炭素鋼より熱膨張係数が大きく[^twi-distortion]、同じ形でも歪みやすい。

| 段階 | 対策 |
|---|---|
| 設計 | 溶接線を減らして曲げで置き換える。溶接の脚長を必要以上に大きくしない。溶接線を中立軸の近くや左右対称に置く |
| 段取り | 治具で拘束する。変形を見込んで逆向きに反らせておく。仮付けの点数と順序を決める |
| 施工 | 連続溶接を断続溶接に変える。対称に進める。入熱の小さい方式を選ぶ |
| 後処理 | 加圧や局所加熱で矯正する |

ステンレスでは溶接で生じた変色（溶接焼け）を酸洗い、電解研磨、バフ研磨などで除く。外観だけでなく、耐食性を保つためにも必要な工程である。

### CAD/CAM・NC・自動化 (Digital Chain & Automation)

```mermaid
sequenceDiagram
    participant D as 設計 CAD
    participant C as 板金 CAM
    participant L as 切断機
    participant B as プレスブレーキ
    participant Q as 検査
    D->>C: 3D モデル / 展開図 (STEP, DXF)
    C->>C: 板厚・材質・K 係数で展開を作り直す
    C->>L: ネスティングと切断プログラム
    C->>B: 曲げ順・型・突き当て位置
    L->>B: 切断した板と識別情報
    B-->>C: 実測した補正値
    B->>Q: 曲げた部品
    Q-->>C: 寸法の外れ
```

凡例: 実線の矢印はデータまたは物の受け渡し、破線の矢印は実績を CAM に戻す流れを表す。

DXF は線の図形を渡せるが、受け取った側で曲げ線の向きや半径の意味を取り違えるおそれがある。材質、板厚、曲げ方向、表裏、公差は図面や属性として明示する。展開図を渡す場合は、どの K 係数で作ったかも伝える。3D モデルを渡し、展開は工場に任せるほうが、工場の実績値を反映しやすい。

自動化の進み方は工程によって違う。

- **切断**: 材料棚、自動搬入、仕分けを組み合わせた長時間の無人運転がしやすい。難しいのは、切った部品を骨組みから外して仕分ける作業である。
- **曲げ**: 型の段取り替え、角度、部品の把持が課題になる。TRUMPF は、上型に組み込んだセンサーやレーザーで角度を測る機能を製品に載せている。クラウニングは最大 6,000 kN/m の荷重に対応し、250 mm 間隔で調整できるという[^trumpf-8000]。別の機種では ±0.5° の角度精度をうたう[^trumpf-7000]。アマダも自動金型交換装置を載せた機種と、1 枚目から試し曲げなしでの角度出しを支援する角度センサーを紹介している[^amada-hg]。いずれもメーカーの公称であり、第三者の測定値ではない。
- **溶接**: ロボットは同じ動きの繰り返しに強い。しかし板金部品は曲げの誤差ですき間が変わるので、導入がうまくいくかどうかは、治具の精度、溶接線の検出、前工程の精度に左右される。

少量多品種では、加工時間より段取り時間の割合が大きくなりやすい。1 個あたりの時間は `段取り時間 / ロット数 + 加工時間` で表せる。段取り 20 分、加工 1 分の仕事なら、100 個では 1 個あたり 1.2 分、5 個では 5 分になる（試算）。自動金型交換で短くなるのは加工時間ではなく段取り時間である。

### 故障と不良の見つけ方 (Troubleshooting)

| 症状 | まず疑うもの | 確かめ方 |
|---|---|---|
| 曲げ後の寸法が全数ずれる | K 係数、バックゲージの原点 | 試験片を曲げ、展開長との差を測る |
| 角度が枚ごとにばらつく | 板厚と材料のロット、圧延方向 | 板厚を測り、同じロットで比べる |
| 中央だけ角度が甘い | クラウニング不足 | 両端と中央の 3 か所を測る |
| 曲げの外側に割れ | 半径不足、圧延方向、バリの向き | 曲げ線の向きと表裏を変えて試す |
| 穴が楕円になる | 穴が曲げ線に近い | 曲げの前後で穴を測る |
| 溶接後に組み付かない | 溶接歪み、仮付けの順序 | 溶接の前後で同じ位置を測る |

## 安全・セキュリティ考察 (Safety & Security Considerations)

ここで挙げる規制は 2026-12-20 時点の要点である。実際に適用するときは、最新の法令を調べ、所轄の労働基準監督署に確認する必要がある。

### プレスブレーキの挟まれ (Crushing Hazard)

プレスブレーキでは、作業者が板を手で支えながら型の近くで作業することがある。労働安全衛生規則はプレス機械について、労働者の身体の一部が危険限界に入らないような措置を事業者に求めている（第 131 条）。動力プレスは 1 年以内ごとに 1 回の定期自主検査が必要で（第 134 条の 3）、これは特定自主検査にあたる（第 135 条の 3）。作業開始前の点検も義務づけられている（第 136 条）[^anei-soku]。2026-01-01 からは、厚生労働大臣が定めた「動力プレス特定自主検査基準」が適用されている[^mhlw-323]。

板を手に持つ作業では型の前面に光のカーテンを張る光線式の安全装置が使いにくい。そこで 2011-07-01 施行の改正で、上型のすぐ近くをレーザー光で監視する「プレスブレーキ用レーザー式安全装置」が認められた。使えるのは、スライドの速度を毎秒 10 mm 以下にでき、その低速では操作部を操作している間だけスライドが動くプレスブレーキである[^mhlw-press]。

同じ改正で、移動するテーブルなどのストローク端の危険を防ぐ措置は、工作機械以外にも広がった。対象の例としてタレットパンチプレスが挙げられている[^mhlw-press]。板を載せて高速で動くテーブルと、建物や設備との間に挟まれる危険があるためである。

### レーザー (Laser Radiation)

クラス 4 の加工用レーザーでは、直接光だけでなく拡散反射も危険になりうる。厚生労働省のクラス別措置基準は、クラス 4 の機器について、管理区域を囲いなどで区画して標識で示すこと、関係者以外の立入りを禁じること、鍵などで作動する構造にすること、緊急停止スイッチや警報装置を設けることなどを求めている[^mhlw-laser]。

レーザー切断機では、加工部を囲う構造が防護の基本になる。囲いの窓やインターロックを無効にしてはならない。ハンドヘルドのレーザー溶接機には囲いがないため、部屋の側で管理区域を作る必要がある。波長約 1070 nm の光は目に見えず、通常の溶接面では防げない。メーカーの資料はこの波長に対応した光学濃度 (OD) 7 以上の保護眼鏡と、クラス 4 に対応した囲いの中での使用を挙げている[^lightweld]。

### 溶接ヒュームと粉じん (Fume & Dust)

国際がん研究機関 (IARC) は 2017 年に、溶接ヒュームを「ヒトに対して発がん性がある」グループ 1 に分類した[^iarc-118]。ステンレスの溶接では六価クロムへのばく露も問題になる[^osha-cr6]。

日本では 2021-04-01 から、溶接ヒュームが特定化学物質として規制されている[^shiga]。金属アーク溶接等作業には、全体換気かそれと同等以上の措置、有効な呼吸用保護具の使用などが求められる。屋内で継続して行う場合は、作業方法を新たに採用または変更するときに、個人サンプリングによる濃度の測定も要る[^mhlw-0422][^mhlw-report]。

厚生労働省の通達は、燃焼ガスやレーザービームを熱源とする溶接と溶断を、この「金属アーク溶接等作業」に含めていない[^mhlw-0422]。ただし、金属を溶かせばヒュームは出る。レーザー切断とレーザー溶接でも、局所排気と集じんを前提に計画すべきである。アルミの粉じんは燃えやすく、集じん機の中で火災や爆発を起こすおそれがあるため、鉄の火花と同じ系統で集めないようにする。

### 酸欠と薬品 (Gases & Chemicals)

窒素やアルゴンは無臭で、漏れても気づきにくい。厚生労働省の検討会報告書は、タンクの内部など通風の悪い場所でシールドガスを使う溶接について、酸素濃度を 18 % 以上に保つか、空気呼吸器などを使う必要があるとしている[^mhlw-report]。溶接焼けの除去に使う酸洗い剤には、強い酸を含むものがある。製品の安全データシート (SDS) を確認し、保護具と廃液の処理を決めておく。

### NC 機械のセキュリティ (CNC Security)

NC 装置はネットワークにつながるコンピュータでもある。Trend Micro は、4 社の CNC コントローラ（Haas、Okuma、Heidenhain、Fanuc）を調べ、侵害、損傷、サービス妨害、ランサムウェア、乗っ取り、データ窃取の 6 種類に攻撃を分類した[^trendmicro]。調査の対象は CNC コントローラで、板金機械を調べたものではない。しかし、加工プログラムを受け取り、工具や材料の補正値をもとに機械を動かす点は共通している。

板金工場で考えられる影響は次のとおりである。

- **補正値の改ざん**: 角度や展開の補正値がわずかに書き換えられても、機械は動き続けるため、不良が増えるまで気づきにくい。
- **停止**: NC 装置やデータサーバーが暗号化されると、図面と加工プログラムを取り出せない。
- **情報の漏えい**: 受託加工では、顧客の図面そのものが守るべき情報になる。

同社は対策として、侵入検知・防御、ネットワークの分割、更新の適用、メーカーの指針に沿った設定を挙げている[^trendmicro]。古い NC 装置は更新できないことも多いため、事務用のネットワークから分け、接続先を絞るのが現実的である。加工プログラムと補正値は、機械の外にもバックアップを置く。保護停止などの安全機能は、NC 装置が侵害されても働くよう独立させておく。制御系の一般論は [`plant-control-scada-security.md`](../energy/plant-control-scada-security.md) を参照。

## 結論 (Conclusions)

板金加工は、切る、曲げる、つなぐという単純な工程の組み合わせに見える。難しいのは、各工程の誤差が次の工程に影響することである。展開の係数が違えば曲げの寸法がずれ、曲げがずれれば溶接のすき間が変わり、溶接すれば熱で歪む。

加工機械を理解するときは、次の 3 点を押さえるとよい。

1. **切断機は速さだけでなく切断面でも比べる。** 板厚、ガス、求める切断面によって有利な方式は変わる。
2. **プレスブレーキでは、溝幅を選ぶと荷重、曲げ半径、最小フランジが同時に決まる。** 材料のばらつきによる角度の誤差は、加工中に測って補正する。
3. **溶接は歪みを前提に設計する。** 溶接線を減らせば、工数、歪み、仕上げの手間、ヒュームがいずれも減る。

自動化の効果も工程ごとに分けて考える必要がある。切断だけを速くすると、曲げと溶接の前に仕掛品がたまりやすい。多品種の工場では、加工を速くするより、段取りを短くし、実績値を設計に戻すほうが生産性を上げやすいと考えられる。

本稿には限界もある。材料定数と損益分岐点の試算は仮定に基づく。機械の性能はメーカーの公称値が中心で、同じ条件で各社を比べた独立の測定は見つけられなかった。レーザーの比較試験も 2009 年のものである。

## 参考文献 (References)

### 加工原理 (Processes)

[^kalpakjian]: Kalpakjian, S., & Schmid, S. R. *Manufacturing Engineering and Technology*. Pearson. — 第 7 版の式 16.1（打ち抜き力）と式 16.8（曲げ力）。式は MIT の講義資料[^mit-hw4]での引用によって確認した。

[^mit-hw4]: [MIT 2.810 Manufacturing Processes and Systems, Homework 4 Solutions (Fall 2015)](https://web.mit.edu/2.810/www/files/homeworks/2015_homeworks/sol/hw4-sheet-forming-solutions-2015.pdf) — Accessed: 2026-12-20.

[^jaes-springback]: González-Coneo, J., Gonzalez-Olier, C., Pedraza-Yepes, C., Higuera-Cobos, O., & Troncoso-Palacio, A. (2023). Analytical method for elastic recovery prediction of air bending sheet. *Journal of Applied Engineering Science*, 21(4), 973–981. https://doi.org/10.5937/jaes0-39481 — Gardiner の式（式 4）と、加工硬化を考慮しないことによる限界。

[^duflou]: Duflou, J. R., Váncza, J., & Aerens, R. (2005). Computer aided process planning for sheet metal bending: A state of the art. *Computers in Industry*, 56(7), 747–771. https://doi.org/10.1016/j.compind.2005.04.001

[^mahrle]: Mahrle, A., & Beyer, E. (2009). Theoretical aspects of fibre laser cutting. *Journal of Physics D: Applied Physics*, 42(17), 175507. https://doi.org/10.1088/0022-3727/42/17/175507

[^twi-cutting]: [Cutting Processes — Laser Cutting (Job Knowledge 52), TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/cutting-processes-laser-cutting-052) — Accessed: 2026-12-20.

[^twi-disc]: [Hilton, P. (2009). Cutting Stainless Steel with Disc and CO2 Lasers. Proceedings of LAMP2009, TWI](https://www.twi-global.com/technical-knowledge/published-papers/cutting-stainless-steel-with-disc-and-co2-lasers) — Accessed: 2026-12-20. 速度と粗さは表 1・表 2 と図 2〜5 の説明による。

[^twi-tig]: [Tungsten Inert Gas (TIG or GTA) Welding (Job Knowledge 6), TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/tungsten-inert-gas-tig-or-gta-welding-006) — Accessed: 2026-12-20.

[^twi-mig]: [MIG Welding (Job Knowledge 4), TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/mig-welding-004) — Accessed: 2026-12-20.

[^twi-migmag]: [What is the difference between MIG and MAG?, TWI](https://www.twi-global.com/technical-knowledge/faqs/faq-what-is-the-difference-between-mig-and-mag) — Accessed: 2026-12-20.

[^twi-spot]: [What is Spot Welding?, TWI](https://www.twi-global.com/technical-knowledge/faqs/what-is-spot-welding) — Accessed: 2026-12-20.

[^twi-distortion]: [Distortion — Types and Causes (Job Knowledge 33), TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/distortion-types-and-causes-033) — Accessed: 2026-12-20.

[^metu-k]: [Sheet Metal Work (MECH 114 講義資料), Middle East Technical University](https://users.metu.edu.tr/sonmez/MECH%20114/Sheet%20Metal%20Work.pdf) — Accessed: 2026-12-20. 「Generic K-Factors」の表。

[^fab-tonnage]: [Taking a deep dive into press brake tonnage, Part I: Improving formulas, The Fabricator](https://www.thefabricator.com/thefabricator/article/bending/taking-a-deep-dive-into-press-brake-tonnage-part-i-improving-formulas) — Accessed: 2026-12-20. 専門誌。検索結果の抜粋で確認した（本文は自動取得を拒否）。

[^fab-sharp]: [How an air bend turns sharp, The Fabricator](https://www.thefabricator.com/thefabricator/article/bending/how-an-air-bend-turns-sharp) — Accessed: 2026-12-20. 専門誌。検索結果の抜粋で確認した（本文は自動取得を拒否）。

### メーカー資料 (Vendor Material)

[^ssab]: [Press force for press brake operation, SSAB](https://www.ssab.com/en/support/how-to-process/how-to-bend/how-to-press-brake/how-to-set-up-the-press-brake/press-force-for-press-brake-operation) — Accessed: 2026-12-20.

[^trumpf-7000]: [TruBend Center Series 7000, TRUMPF](https://www.trumpf.com/en_US/products/machines-systems/bending-machines/trubend-center-series-7000) — Accessed: 2026-12-20.

[^trumpf-8000]: [TruBend Series 8000 new generation, TRUMPF](https://www.trumpf.com/en_CA/products/machines-systems/bending-machines/trubend-series-8000-new-generation) — Accessed: 2026-12-20.

[^amada-hg]: [アセンブリー生産対応ベンディングマシン『HG-ATCシリーズ』, アマダ（イプロス掲載）](https://pr.mono.ipros.com/amada/product/detail/2000826380) — Accessed: 2026-12-20.

[^lightweld]: [Everything You Need to Know About Laser Welding Safety, LightWELD (IPG Photonics)](https://www.lightweld.com/the-weld-shop/everything-you-need-to-know-about-laser-welding-safety/) — Accessed: 2026-12-20. 米国向けの説明。

### 分類・規制・安全 (Classification, Regulation & Safety)

[^estat-2446]: [日本標準産業分類 2446 製缶板金業, e-Stat](https://www.e-stat.go.jp/classifications/terms/10/04/2446) — Accessed: 2026-12-20.

[^estat-2452]: [日本標準産業分類 2452 金属プレス製品製造業（アルミニウム・同合金を除く）, e-Stat](https://www.e-stat.go.jp/classifications/terms/10/04/2452) — Accessed: 2026-12-20.

[^anei-soku]: [労働安全衛生規則 第 131 条〜第 137 条, 労働新聞社](https://www.rodo.co.jp/laws/117059/) — Accessed: 2026-12-20.

[^mhlw-323]: [動力プレス特定自主検査基準（令和 7 年厚生労働省告示第 323 号）, 厚生労働省](https://www.mhlw.go.jp/content/11300000/001676117.pdf) — Accessed: 2026-12-20. 令和 8 年 1 月 1 日から適用。

[^mhlw-press]: [機械による労働災害防止対策を強化するため労働安全衛生規則を改正しました（プレス機械対策を中心に）, 厚生労働省](https://www.mhlw.go.jp/new-info/kobetu/roudou/gyousei/anzen/dl/1104-1.pdf) — Accessed: 2026-12-20. 平成 23 年 7 月 1 日施行。

[^mhlw-laser]: [レーザー機器のクラス別措置基準（別記）, 安全衛生情報センター](https://anzeninfo.mhlw.go.jp/horei/hor1-46/hor1-46-9-1-3.html) — Accessed: 2026-12-20.

[^mhlw-0422]: [労働安全衛生法施行令の一部を改正する政令等の施行について（令和 2 年 4 月 22 日 基発 0422 第 4 号）, 厚生労働省](https://www.mhlw.go.jp/content/11300000/000725706.pdf) — Accessed: 2026-12-20. 特化則第 38 条の 21 の「金属アーク溶接等作業」の範囲。

[^mhlw-report]: [令和元年度 化学物質による労働者の健康障害防止措置に係る検討会報告書（マンガン及びその化合物並びに溶接ヒューム）, 厚生労働省 (2020-02-10)](https://www.mhlw.go.jp/content/11302000/000593564.pdf) — Accessed: 2026-12-20.

[^shiga]: [化学物質対策（主に溶接ヒュームに係る法改正）, 東近江労働基準監督署](https://jsite.mhlw.go.jp/shiga-roudoukyoku/content/contents/000962269.pdf) — Accessed: 2026-12-20.

[^iarc-118]: Guha, N., et al. (2017). Carcinogenicity of welding, molybdenum trioxide, and indium tin oxide. *The Lancet Oncology*, 18(5), 581–582. https://doi.org/10.1016/S1470-2045(17)30255-3 — IARC Monographs Volume 118 の評価の要約。

[^osha-cr6]: [Hexavalent Chromium, OSHA](https://www.osha.gov/hexavalent-chromium) — Accessed: 2026-12-20.

[^trendmicro]: [Uncovering Security Blind Spots in CNC Machines, Trend Micro (2022-10-24)](https://www.trendmicro.com/en/research/22/j/uncovering-security-blind-spots-in-cnc-machines.html) — Accessed: 2026-12-20.

### 関連文書 (Related Documents in Daedalus)

- [`../motors/electric-motor-drives.md`](../motors/electric-motor-drives.md) — サーボプレスブレーキや搬送軸を動かすモータと駆動装置。
- [`../robotics/robotics-fundamentals.md`](../robotics/robotics-fundamentals.md) — 曲げロボットや溶接ロボットの機構と制御。
- [`../automotive/ev/tesla-software-manufacturing.md`](../automotive/ev/tesla-software-manufacturing.md) — プレスと溶接の車体を、大型鋳造で置き換える例。
- [`../aerospace/spacex-manufacturing.md`](../aerospace/spacex-manufacturing.md) / [`../aerospace/rocket-structures-tanks.md`](../aerospace/rocket-structures-tanks.md) — ステンレス溶接構造と摩擦攪拌接合。
- [`../energy/plant-control-scada-security.md`](../energy/plant-control-scada-security.md) — 制御システムのセキュリティ。
- [`../../foundations/mathematics/discrete-logic/computational-complexity.md`](../../foundations/mathematics/discrete-logic/computational-complexity.md) — 組合せ爆発と計算量。
