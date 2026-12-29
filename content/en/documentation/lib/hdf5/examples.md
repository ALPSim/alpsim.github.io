
---
title: Examples
description: "Examples of Using hdf5 Library"
weight: 2
---

The snippets below use the class `alps::hdf5::archive` and need `#include <alps/hdf5.hpp>` (or `alps/hdf5/archive.hpp` plus `alps/hdf5/vector.hpp` for `std::vector` and `alps/hdf5/pointer.hpp` for C arrays). The second constructor argument is the file mode: `"r"` (read, the default), `"w"` (write; replaces an existing file) or `"a"` (write; appends to an existing file).

### write a scalar to hdf5

```cpp
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/value", 42);
```

### read a scalar from hdf5

```cpp
alps::hdf5::archive ar("data.h5");
int i;
ar >> alps::make_pvp("/value", i);
```

### read a scalar as string

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/value", s);
```

### write a std::vector to hdf5

```cpp
alps::hdf5::archive ar("data.h5", "w");
std::vector<double> vec(5, 42);
ar << alps::make_pvp("/path/2/vec", vec);
```

### read a std::vector from hdf5

```cpp
std::vector<double> vec;
alps::hdf5::archive ar("data.h5");
ar >> alps::make_pvp("/path/2/vec", vec);
```

### write a string to hdf5

```cpp
std::string str("foobar");
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/foo/bar", str);
```

### read a string from hdf5 {#read-a-string-form-hdf5}

```cpp
alps::hdf5::archive ar("data.h5");
std::string str;
ar >> alps::make_pvp("/foo/bar", str);
```

### write a c-array to hdf5

```cpp
long *d = new long[17];
// fill the array
alps::hdf5::archive ar("data.h5", "w");
ar << alps::make_pvp("/c/array", d, 17);
delete[] d;
```

### read a c-array from hdf5

```cpp
alps::hdf5::archive ar("data.h5");
std::size_t size = ar.extent("/c/array")[0];
long *d = new long[size];
ar >> alps::make_pvp("/c/array", d, size);
delete[] d;
```

### write / read a class to / from hdf5 (if the path inside a class does not start with "/", it is taken as a relative path, e.g. `d` will be saved to "/my/class/value") {#write--read-a-class-to--from-hdf5-if-the-path-inside-a-class-does-not-start-with--it-is-taken-as-a-relative-path-eg-d-will-be-saved-to-myclassvalue}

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
        
### write / read a custom type to / from hdf5 {#write--read-an-custom-type-to--from-hdf5}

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

### write an attribute to hdf5 (an attribute can only be of scalar type or a string) {#write-an-attribute-to-hdf5-an-attributes-can-only-be-scalar-type-or-string}

```cpp
alps::hdf5::archive ar("data.h5", "w");
// the parent of an attribute must exist
ar.create_group("/foo");
ar << alps::make_pvp("/foo/@bar", std::string("hello"));
```

### read an attribute from hdf5

```cpp
alps::hdf5::archive ar("data.h5");
std::string s;
ar >> alps::make_pvp("/foo/@bar", s);
```
