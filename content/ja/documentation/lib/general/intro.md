---
title: "はじめに"
description: "ALPS General ライブラリの紹介"
weight: 1
---

これは複数の ALPS ライブラリで使われるコードを集めたものです。ここで提供されるヘッダーファイルとライブラリは、正式にサポートされている他のライブラリの実装の詳細とみなすべきもので、予告なく変更されることがあります。

このライブラリのヘッダーの機能は、Boost C++ ライブラリのような標準的なライブラリへ移すか、一部を分野ごとのライブラリとして切り出したいと考えています。

アイデア、提案、貢献を歓迎します。このライブラリの一部を使いたい場合はご連絡ください。正式リリースにふさわしい形にするために一緒に取り組みましょう。

ソースツリーでは、これらのヘッダーはもう 1 つのディレクトリにまとまってはいません。以下の各グループに、現在置かれている `src/alps/` のディレクトリを示します。

- 設定
    - alps/config.h には設定オプションが含まれます。これはソースツリーにはありません。ALPS の構成時に CMake が `cmake/config/config.h.in` から生成します。

- トレイトクラス（`utilities/`）
    - alps/type_traits/ のヘッダー（is_complex.hpp、element_type.hpp など）には、標準ライブラリや Boost ライブラリにない型特性が含まれます。

- 文字関数（`utilities/`）
    - alps/cctype.h は <cctype> をインクルードし、一部の実装が undef し忘れている有害なマクロを undef します。

- ビット演算
    - alps/utility/bitops.hpp（Cray の組み込み関数にならったビット演算）は非推奨です。リリース 3.1.0 ではまだインストールされますが、開発版からは削除されました。

- 数学関数と関数オブジェクト（`numerics/`、`random/`）
    - alps/functional.h には、標準ライブラリや Boost ライブラリにない数学的な関数オブジェクトが含まれます。
    - alps/numeric/ のヘッダー（abs2.hpp、binomial.hpp など）には、標準ライブラリや Boost ライブラリにない数学関数が含まれます。
    - alps/random.h（`random/` にある）には、ベクトルをランダムに並べ替える関数と、高速なバッファ付き乱数生成器クラスが含まれます。

- パラメータとその評価のためのクラス（`utilities/`、`legacy_parameters/`、`expression/`）
    - alps/stringvalue.h（`utilities/` にある）：任意の数値、真偽値、文字列の値を文字列表現で保持できるクラス。
    - alps/parameter/parameters.h：名前で識別されるパラメータを保持するクラス。
    - alps/parameter/parameterlist.h：Parameters の集まり。
    - alps/expression.h（`expression/` にある）：式を限定的に記号評価する Expression クラス。
    - これらは古いプログラムと、格子・模型ライブラリが使うパラメータです。新しいプログラムは [Params ライブラリ](../../params)の型付きパラメータを使います。

- 固定容量の STL コンテナ（`containers/`）
    - alps/fixed_capacity_vector.h：容量が固定された STL 準拠のベクトルクラス。
    - alps/fixed_capacity_deque.h：容量が固定された STL 準拠の deque クラス。
    - alps/fixed_capacity_traits.h：固定容量コンテナのためのトレイトクラス。
    - alps/fixed_capacity_fwd.h：固定容量コンテナの前方宣言。
