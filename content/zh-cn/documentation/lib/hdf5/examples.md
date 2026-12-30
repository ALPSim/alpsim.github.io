
---
title: "示例"
description: "hdf5 库的使用示例"
weight: 2
---

以下代码片段使用类 `alps::hdf5::archive`，需要 `#include <alps/hdf5.hpp>`（或者 `alps/hdf5/archive.hpp`，并对 `std::vector` 加上 `alps/hdf5/vector.hpp`、对 C 数组加上 `alps/hdf5/pointer.hpp`）。构造函数的第二个参数是文件模式：`"r"`（读取，默认）、`"w"`（写入；替换已有文件）或 `"a"`（写入；追加到已有文件）。

### 将标量写入 hdf5 {#write-a-scalar-to-hdf5}

```cpp
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/value", 42);
```

### 从 hdf5 读取标量 {#read-a-scalar-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
int i;
ar >> alps::make_pvp("/value", i);
```

### 将标量作为字符串读取 {#read-a-scalar-as-string}

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/value", s);
```

### 将 std::vector 写入 hdf5 {#write-a-stdvector-to-hdf5}

```cpp
alps::hdf5::archive ar("data.h5", "w");
std::vector<double> vec(5, 42);
ar << alps::make_pvp("/path/2/vec", vec);
```

### 从 hdf5 读取 std::vector {#read-a-stdvector-from-hdf5}

```cpp
std::vector<double> vec;
alps::hdf5::archive ar("data.h5");
ar >> alps::make_pvp("/path/2/vec", vec);
```

### 将字符串写入 hdf5 {#write-a-string-to-hdf5}

```cpp
std::string str("foobar");
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/foo/bar", str);
```

### 从 hdf5 读取字符串 {#read-a-string-form-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::string str;
ar >> alps::make_pvp("/foo/bar", str);
```

### 将 C 数组写入 hdf5 {#write-a-c-array-to-hdf5}

```cpp
long *d = new long[17];
// 填充数组
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/c/array", d, 17);
delete[] d;
```

### 从 hdf5 读取 C 数组 {#read-a-c-array-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::size_t size = ar.extent("/c/array")[0];
long *d = new long[size];
ar >> alps::make_pvp("/c/array", d, size);
delete[] d;
```

### 将类写入 hdf5 / 从 hdf5 读取类（如果类内部的路径不以 "/" 开头，则视为相对路径。例如 `d` 将被保存到 "/my/class/value"） {#write--read-a-class-to--from-hdf5-if-the-path-inside-a-class-does-not-start-with--it-is-taken-as-a-relative-path-eg-d-will-be-saved-to-myclassvalue}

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
        
### 将自定义类型写入 hdf5 / 从 hdf5 读取 {#write--read-an-custom-type-to--from-hdf5}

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

### 将属性写入 hdf5（属性只能是标量类型或字符串） {#write-an-attribute-to-hdf5-an-attributes-can-only-be-scalar-type-or-string}

```cpp
alps::hdf5::archive ar("data.h5", "w");
// 属性的父节点必须已存在
ar.create_group("/foo");
ar << alps::make_pvp("/foo/@bar", std::string("hello"));
```

### 从 hdf5 读取属性 {#read-an-attribute-from-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/foo/@bar", s);
```
