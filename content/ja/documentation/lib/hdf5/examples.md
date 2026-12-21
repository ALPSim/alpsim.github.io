
---
title: "使用例"
description: "hdf5 ライブラリの使用例"
weight: 2
---

以下のコード片はクラス `alps::hdf5::archive` を使用しており、`#include <alps/hdf5.hpp>`（または `alps/hdf5/archive.hpp` に加えて、`std::vector` 用の `alps/hdf5/vector.hpp` と C 配列用の `alps/hdf5/pointer.hpp`）が必要です。コンストラクタの第 2 引数はファイルモードで、`"r"`（読み込み、デフォルト）、`"w"`（書き込み。既存のファイルを置き換えます）、`"a"`（書き込み。既存のファイルに追記します）のいずれかです。

### スカラーを hdf5 に書き込む {#write-a-scalar-to-hdf5}

```cpp
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/value", 42);
```

### hdf5 からスカラーを読み込む {#read-a-scalar-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
int i;
ar >> alps::make_pvp("/value", i);
```

### スカラーを文字列として読み込む {#read-a-scalar-as-string}

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/value", s);
```

### std::vector を hdf5 に書き込む {#write-a-stdvector-to-hdf5}

```cpp
alps::hdf5::archive ar("data.h5", "w");
std::vector<double> vec(5, 42);
ar << alps::make_pvp("/path/2/vec", vec);
```

### hdf5 から std::vector を読み込む {#read-a-stdvector-from-hdf5}

```cpp
std::vector<double> vec;
alps::hdf5::archive ar("data.h5");
ar >> alps::make_pvp("/path/2/vec", vec);
```

### 文字列を hdf5 に書き込む {#write-a-string-to-hdf5}

```cpp
std::string str("foobar");
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/foo/bar", str);
```

### hdf5 から文字列を読み込む {#read-a-string-form-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::string str;
ar >> alps::make_pvp("/foo/bar", str);
```

### C 配列を hdf5 に書き込む {#write-a-c-array-to-hdf5}

```cpp
long *d = new long[17];
// 配列に値を詰める
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/c/array", d, 17);
delete[] d;
```

### hdf5 から C 配列を読み込む {#read-a-c-array-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::size_t size = ar.extent("/c/array")[0];
long *d = new long[size];
ar >> alps::make_pvp("/c/array", d, size);
delete[] d;
```

### クラスを hdf5 に書き込む／hdf5 から読み込む（クラス内のパスが "/" で始まらない場合は相対パスとして扱われます。例えば `d` は "/my/class/value" に保存されます） {#write--read-a-class-to--from-hdf5-if-the-path-inside-a-class-does-not-start-with--it-is-taken-as-a-relative-path-eg-d-will-be-saved-to-myclassvalue}

```cpp
class my_class {
    public:
        my_class(double v = 0): d(v) {}
        double get_value() { return d; }
        void save(alps::hdf5::archive & ar) const { ar << alps::make_pvp("value", d); }
        void load(alps::hdf5::archive & ar) { ar >> alps::make_pvp("value", d); }
    private:
        double d;
};
int main() {
    {
        my_class c(42);
        alps::hdf5::archive ar("data.h5", "w");
        ar << alps::make_pvp("/my/class", c);
    }
    {
        my_class c;
        alps::hdf5::archive ar("data.h5");
        ar >> alps::make_pvp("/my/class", c);
    }
}
```
        
### カスタム型を hdf5 に書き込む／hdf5 から読み込む {#write--read-an-custom-type-to--from-hdf5}

```cpp
typedef enum { A = 13, B = 23 } enum_type;
namespace alps {
    namespace hdf5 {
        void save(
              archive & ar
            , std::string const & path
            , enum_type const & value
            , std::vector<std::size_t> size = std::vector<std::size_t>()
            , std::vector<std::size_t> chunk = std::vector<std::size_t>()
            , std::vector<std::size_t> offset = std::vector<std::size_t>()
        ) {
            ar << alps::make_pvp(path, int(value));
        }
        void load(
              archive & ar
            , std::string const & path
            , enum_type & value
            , std::vector<std::size_t> chunk = std::vector<std::size_t>()
            , std::vector<std::size_t> offset = std::vector<std::size_t>()
        ) {
            int tmp;
            ar >> alps::make_pvp(path, tmp);
            switch (tmp) {
                case 13: value = A; break;
                case 23: value = B; break;
            }
        }
    }
}
int main() {
    {
        enum_type e = A;
        alps::hdf5::archive ar("data.h5", "w");
        ar << alps::make_pvp("/my/enum", e);
    }
    {
        alps::hdf5::archive ar("data.h5");
        enum_type e;
        ar >> alps::make_pvp("/my/enum", e);
    }
}
```

### 属性を hdf5 に書き込む（属性にはスカラー型または文字列のみ使用できます） {#write-an-attribute-to-hdf5-an-attributes-can-only-be-scalar-type-or-string}

```cpp
alps::hdf5::archive ar("data.h5", "w");
// 属性の親は存在している必要があります
ar.create_group("/foo");
ar << alps::make_pvp("/foo/@bar", std::string("hello"));
```

### hdf5 から属性を読み込む {#read-an-attribute-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/foo/@bar", s);
```
