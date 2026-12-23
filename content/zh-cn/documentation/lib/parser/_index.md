---
title: "ALPS/Parser 库"
description: "ALPS 解析器库"
weight: 5
---


## 概要 {#summary}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`namespace `[`alps`](#namespace-alps) | 
`namespace `[`alps::detail`](#namespace-alpsdetail) | 
`namespace `[`alps::xml`](#namespace-alpsxml) | 
`namespace `[`std`](#namespace-std) | 

## namespace `alps` 


### 成员 {#members}

#### `public std::string `[`parse_identifier`](#public-stdstring-parse_identifierstdistream--in)`(std::istream & in)` 

从 `std::istream` 读取 XML 标签名或属性名。

#### `public std::string `[`parse_parameter_name`](#public-stdstring-parse_parameter_namestdistream--in)`(std::istream & in)` 

从 `std::istream` 读取 ALPS 参数名。

有效字符除 XML 标识符中允许的字符外，还包括 `'`，此外还可以是由 `[ ... ]` 字符包围的任意字符序列（包括空白），例如 `MEASURE[Staggered Magnetization^2]`。

#### `public std::string `[`read_until`](#public-stdstring-read_untilstdistream--inchar-end)`(std::istream & in,char end)` 

读取直到下一次出现字符 *end*。如果先到达流的末尾，则抛出 `std::runtime_error`。

#### 参数 {#parameters}
* `in` 要读取的流 

* `end` 读取到此字符为止 

#### 返回值 {#returns}
包含所读取字符的字符串，不包括首尾空白，也不包括终止字符 *end*。

#### `public ALPS_DECL void `[`check_character`](#public-alps_decl-void-check_characterstdistream--inchar-cconst-stdstring--err)`(std::istream & in,char c,const std::string & err)` 

检查从流中读取的下一个（非空白）字符是否为 *c*。

#### 参数 {#parameters-1}
* `in` 要读取的流 

* `c` 应读取到的字符 

* `err` 下一个字符不是 *c* 时使用的错误信息。 

#### 异常 {#exceptions}
* `std::runtime_error(err)`：如果下一个字符不是 *c*。

读取下一个字符（跳过空白），检查它是否与作为参数 *c* 传入的字符相同，否则抛出 `std::runtime_error`。

#### `public `[`XMLTag`](#struct-alpsxmltag)` `[`parse_tag`](#public-xmltag-parse_tagstdistream--inbool-skip_comments)`(std::istream & in,bool skip_comments)` 

解析一个 XML 标签。

#### 参数 {#parameters-2}
* `in` 要读取的流 

* `skip_comments` 若为 true，函数在解析时跳过所有注释和处理指令 

#### 返回值 {#returns-1}
包含该标签信息的 [`XMLTag`](#struct-alpsxmltag) 结构体

#### `public std::string `[`parse_content`](#public-stdstring-parse_contentstdistream--in)`(std::istream & in)` 

读取元素的内容，直到遇到第一个 < 字符。

#### `public void `[`skip_element`](#public-void-skip_elementstdistream--inconst-xmltag--tag)`(std::istream & in,const `[`XMLTag`](#struct-alpsxmltag)` & tag)` 

跳过一个 XML 元素。

#### 参数 {#parameters-3}
* `in` 要读取的流 

* `tag` 要跳过的元素的开始标签。函数会一直读取，直到找到与作为参数传入的 *tag* 对应的结束标签。

#### `public void `[`check_tag`](#public-void-check_tagstdistream--inconst-stdstring--name)`(std::istream & in,const std::string & name)` 

检查 XML 文件中的下一个标签是否具有给定的名称。

#### 参数 {#parameters-4}
* `in` 要读取的流 

* `name` 期望的标签名 

#### 异常 {#exceptions-1}
* `std::runtime_error`：如果从流 *in* 读取的下一个标签不具有参数 *name* 给定的名称。

#### `public std::string `[`convert`](#public-stdstring-convertconst-stdstring--str)`(const std::string & str)` 

#### `public inline `[`detail::header_t`](#struct-alpsdetailheader_t)` `[`header`](#public-inline-detailheader_t-headerconst-stdstring--enc)`(const std::string & enc)` 

#### `public inline `[`detail::stylesheet_t`](#struct-alpsdetailstylesheet_t)` `[`stylesheet`](#public-inline-detailstylesheet_t-stylesheetconst-stdstring--url)`(const std::string & url)` 

#### `public inline `[`detail::pi_t`](#struct-alpsdetailpi_t)` `[`processing_instruction`](#public-inline-detailpi_t-processing_instructionconst-stdstring--name)`(const std::string & name)` 

#### `public inline `[`detail::start_tag_t`](#struct-alpsdetailstart_tag_t)` `[`start_tag`](#public-inline-detailstart_tag_t-start_tagconst-stdstring--name)`(const std::string & name)` 

#### `public inline `[`detail::end_tag_t`](#struct-alpsdetailend_tag_t)` `[`end_tag`](#public-inline-detailend_tag_t-end_tagconst-stdstring--name)`(const std::string & name)` 

#### `public template<>`  <br/>`inline `[`detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value)` `[`attribute`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value)`(const std::string & name,const T & value)` 

#### `public inline `[`detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value)` `[`xml_namespace`](#public-inline-detailattribute_t-xml_namespaceconst-stdstring--nameconst-stdstring--url)`(const std::string & name,const std::string & url)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`start_comment`](#public-inline-oxstreamstart_commentoxstream--oxs)`(`[`oxstream`](#class-alpsoxstream)` & oxs)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`end_comment`](#public-inline-oxstreamend_commentoxstream--oxs)`(`[`oxstream`](#class-alpsoxstream)` & oxs)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`start_cdata`](#public-inline-oxstreamstart_cdataoxstream--oxs)`(`[`oxstream`](#class-alpsoxstream)` & oxs)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`end_cdata`](#public-inline-oxstreamend_cdataoxstream--oxs)`(`[`oxstream`](#class-alpsoxstream)` & oxs)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`no_linebreak`](#public-inline-oxstreamno_linebreakoxstream--oxs)`(`[`oxstream`](#class-alpsoxstream)` & oxs)` 

#### `public template<>`  <br/>`inline std::string `[`precision`](#public-template--inline-stdstring-precisionconst-t--dint-n)`(const T & d,int n)` 

#### `public ALPS_DECL std::string `[`xslt_path`](#public-alps_decl-stdstring-xslt_pathconst-stdstring--stylefile)`(const std::string & stylefile)` 

给定 XSLT 文件名，返回其完整路径。

默认行为是直接返回文件名。

如果设置了环境变量 ALPS_XSLT_PATH，则使用 ALPS_XSLT_PATH 的内容代替默认路径。

#### `public ALPS_DECL std::string `[`search_xml_library_path`](#public-alps_decl-stdstring-search_xml_library_pathconst-stdstring--file)`(const std::string & file)` 

返回指定 XML 文件的完整路径，并检查该文件是否存在。

该函数在指定文件名前加上 ALPS XML/XSLT 库目录的路径。 
#### 异常 {#exceptions-2}
* `std::runtime_error`：如果该文件不存在于 ALPS XML/XSLT 库目录中。

#### `public ALPS_DECL void `[`copy_stylesheet`](#public-alps_decl-void-copy_stylesheetboostfilesystempath-const--dir)`(boost::filesystem::path const & dir)` 

将 ALPS.xsl 样式表复制到指定目录。

该函数将 ALPS.xsl 样式表复制到指定目录。若已存在名为 ALPS.xsl 的文件，则不会覆盖。

## class `alps::CompositeXMLHandler` 

```
class alps::CompositeXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-1}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`CompositeXMLHandler`](#public-inline--compositexmlhandlerconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual  `[`~CompositeXMLHandler`](#public-inline-virtual--compositexmlhandler)`()` | 
`public inline void `[`clear_handler`](#public-inline-void-clear_handler)`()` | 
`public void `[`add_handler`](#public-void-add_handlerxmlhandlerbase--handler)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` & handler)` | 
`public bool `[`has_handler`](#public-bool-has_handlerconst-xmlhandlerbase--handler-const)`(const `[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` & handler) const` | 
`public bool `[`has_handler`](#public-bool-has_handlerconst-stdstring--name-const)`(const std::string & name) const` | 
`public virtual void `[`start_element`](#public-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public virtual void `[`end_element`](#public-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public virtual void `[`text`](#public-virtual-void-textconst-stdstring--text)`(const std::string & text)` | 
`protected inline virtual void `[`start_top`](#protected-inline-virtual-void-start_topconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`protected inline virtual void `[`end_top`](#protected-inline-virtual-void-end_topconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`protected inline virtual void `[`start_child`](#protected-inline-virtual-void-start_childconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`protected inline virtual bool `[`start_element_impl`](#protected-inline-virtual-bool-start_element_implconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`protected inline virtual bool `[`end_element_impl`](#protected-inline-virtual-bool-end_element_implconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`protected inline virtual bool `[`text_impl`](#protected-inline-virtual-bool-text_implconst-stdstring-)`(const std::string &)` | 

### 成员 {#members-1}

#### `public inline  `[`CompositeXMLHandler`](#public-inline--compositexmlhandlerconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual  `[`~CompositeXMLHandler`](#public-inline-virtual--compositexmlhandler)`()` 

#### `public inline void `[`clear_handler`](#public-inline-void-clear_handler)`()` 

#### `public void `[`add_handler`](#public-void-add_handlerxmlhandlerbase--handler)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` & handler)` 

#### `public bool `[`has_handler`](#public-bool-has_handlerconst-xmlhandlerbase--handler-const)`(const `[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` & handler) const` 

#### `public bool `[`has_handler`](#public-bool-has_handlerconst-stdstring--name-const)`(const std::string & name) const` 

#### `public virtual void `[`start_element`](#public-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public virtual void `[`end_element`](#public-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public virtual void `[`text`](#public-virtual-void-textconst-stdstring--text)`(const std::string & text)` 

#### `protected inline virtual void `[`start_top`](#protected-inline-virtual-void-start_topconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `protected inline virtual void `[`end_top`](#protected-inline-virtual-void-end_topconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `protected inline virtual void `[`start_child`](#protected-inline-virtual-void-start_childconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `protected inline virtual bool `[`start_element_impl`](#protected-inline-virtual-bool-start_element_implconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `protected inline virtual bool `[`end_element_impl`](#protected-inline-virtual-bool-end_element_implconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `protected inline virtual bool `[`text_impl`](#protected-inline-virtual-bool-text_implconst-stdstring-)`(const std::string &)` 

## class `alps::DummyXMLHandler` 

```
class alps::DummyXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-2}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` | 

### 成员 {#members-2}

#### `public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` 

## class `alps::oxstream` 

### 概要 {#summary-3}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public  `[`oxstream`](#public--oxstream)`()` | 
`public  `[`oxstream`](#public--oxstreamstdostream--osuint32_t-incr)`(std::ostream & os,uint32_t incr)` | 
`public  `[`oxstream`](#public--oxstreamconst-boostfilesystempath--fileuint32_t-incr)`(const boost::filesystem::path & file,uint32_t incr)` | 
`public  `[`~oxstream`](#public--oxstream-1)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailheader_t--c)`(const `[`detail::header_t`](#struct-alpsdetailheader_t)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailstart_tag_t--c)`(const `[`detail::start_tag_t`](#struct-alpsdetailstart_tag_t)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailend_tag_t--c)`(const `[`detail::end_tag_t`](#struct-alpsdetailend_tag_t)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailstylesheet_t--c)`(const `[`detail::stylesheet_t`](#struct-alpsdetailstylesheet_t)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailattribute_t--c)`(const `[`detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailpi_t--c)`(const `[`detail::pi_t`](#struct-alpsdetailpi_t)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`start_comment`](#public-oxstreamstart_comment)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`end_comment`](#public-oxstreamend_comment)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`start_cdata`](#public-oxstreamstart_cdata)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`end_cdata`](#public-oxstreamend_cdata)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`no_linebreak`](#public-oxstreamno_linebreak)`()` | 
`public inline `[`oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-oxstreamendl)`()` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-xmlattribute--c)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & c)` | 
`public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-xmlattributes--c)`(const `[`XMLAttributes`](#class-alpsxmlattributes)` & c)` | 
`public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-stdstring--t)`(const std::string & t)` | 
`public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-char-t)`(const char t)` | 
`public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-char--t)`(const char * t)` | 
`public template<>`  <br/>`inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-template--inline-oxstreamoperatorconst-stdcomplex-t---t)`(const std::complex< T > & t)` | 
`public template<>`  <br/>`inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-template--inline-oxstreamoperatortconst-stdstring--fn)`(T(*)(const std::string &) fn)` | 
`public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatoroxstream-oxstream-oxs-fn)`(`[`oxstream`](#class-alpsoxstream)` &(*)(`[`oxstream`](#class-alpsoxstream)` &oxs) fn)` | 
`public inline std::ostream & `[`stream`](#public-inline-stdostream--stream)`()` | 
`protected `[`oxstream`](#class-alpsoxstream)` & `[`text_str`](#protected-oxstreamtext_strconst-stdstring--text)`(const std::string & text)` | 
`protected void `[`output`](#protected-void-outputbool-close)`(bool close)` | 
`protected void `[`output_offset`](#protected-void-output_offset)`()` | 

### 成员 {#members-3}

#### `public  `[`oxstream`](#public--oxstream)`()` 

#### `public  `[`oxstream`](#public--oxstreamstdostream--osuint32_t-incr)`(std::ostream & os,uint32_t incr)` 

#### `public  `[`oxstream`](#public--oxstreamconst-boostfilesystempath--fileuint32_t-incr)`(const boost::filesystem::path & file,uint32_t incr)` 

#### `public  `[`~oxstream`](#public--oxstream-1)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailheader_t--c)`(const `[`detail::header_t`](#struct-alpsdetailheader_t)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailstart_tag_t--c)`(const `[`detail::start_tag_t`](#struct-alpsdetailstart_tag_t)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailend_tag_t--c)`(const `[`detail::end_tag_t`](#struct-alpsdetailend_tag_t)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailstylesheet_t--c)`(const `[`detail::stylesheet_t`](#struct-alpsdetailstylesheet_t)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailattribute_t--c)`(const `[`detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-detailpi_t--c)`(const `[`detail::pi_t`](#struct-alpsdetailpi_t)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`start_comment`](#public-oxstreamstart_comment)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`end_comment`](#public-oxstreamend_comment)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`start_cdata`](#public-oxstreamstart_cdata)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`end_cdata`](#public-oxstreamend_cdata)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`no_linebreak`](#public-oxstreamno_linebreak)`()` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-oxstreamendl)`()` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-xmlattribute--c)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & c)` 

#### `public `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-oxstreamoperatorconst-xmlattributes--c)`(const `[`XMLAttributes`](#class-alpsxmlattributes)` & c)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-stdstring--t)`(const std::string & t)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-char-t)`(const char t)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatorconst-char--t)`(const char * t)` 

#### `public template<>`  <br/>`inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-template--inline-oxstreamoperatorconst-stdcomplex-t---t)`(const std::complex< T > & t)` 

#### `public template<>`  <br/>`inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-template--inline-oxstreamoperatortconst-stdstring--fn)`(T(*)(const std::string &) fn)` 

#### `public inline `[`oxstream`](#class-alpsoxstream)` & `[`operator<<`](#public-inline-oxstreamoperatoroxstream-oxstream-oxs-fn)`(`[`oxstream`](#class-alpsoxstream)` &(*)(`[`oxstream`](#class-alpsoxstream)` &oxs) fn)` 

#### `public inline std::ostream & `[`stream`](#public-inline-stdostream--stream)`()` 

#### `protected `[`oxstream`](#class-alpsoxstream)` & `[`text_str`](#protected-oxstreamtext_strconst-stdstring--text)`(const std::string & text)` 

#### `protected void `[`output`](#protected-void-outputbool-close)`(bool close)` 

#### `protected void `[`output_offset`](#protected-void-output_offset)`()` 

## class `alps::PrintXMLHandler` 

```
class alps::PrintXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-4}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`PrintXMLHandler`](#public-inline--printxmlhandlerstdostream--os)`(std::ostream & os)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text)`(const std::string & text)` | 

### 成员 {#members-4}

#### `public inline  `[`PrintXMLHandler`](#public-inline--printxmlhandlerstdostream--os)`(std::ostream & os)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text)`(const std::string & text)` 

## class `alps::SimpleXMLHandler` 

```
class alps::SimpleXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-5}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`SimpleXMLHandler`](#public-inline--simplexmlhandlerconst-stdstring--basenamet--valconst-stdstring--attr)`(const std::string & basename,T & val,const std::string & attr)` | 
`public inline virtual  `[`~SimpleXMLHandler`](#public-inline-virtual--simplexmlhandler)`()` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type-1)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type-1)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text-1)`(const std::string & text)` | 
`typedef `[`value_type`](#typedef-value_type) | 

### 成员 {#members-5}

#### `public inline  `[`SimpleXMLHandler`](#public-inline--simplexmlhandlerconst-stdstring--basenamet--valconst-stdstring--attr)`(const std::string & basename,T & val,const std::string & attr)` 

#### `public inline virtual  `[`~SimpleXMLHandler`](#public-inline-virtual--simplexmlhandler)`()` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type-1)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type-1)`(const std::string & name,xml::tag_type type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text-1)`(const std::string & text)` 

#### `typedef `[`value_type`](#typedef-value_type) 

## class `alps::StylesheetXMLHandler` 

```
class alps::StylesheetXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-6}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`StylesheetXMLHandler`](#public-inline--stylesheetxmlhandlerstdstring--style)`(std::string & style)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes--attributesxmltag_type-type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type-1)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--1)`(const std::string &)` | 

### 成员 {#members-6}

#### `public inline  `[`StylesheetXMLHandler`](#public-inline--stylesheetxmlhandlerstdstring--style)`(std::string & style)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes--attributesxmltag_type-type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type-1)`(const std::string &,xml::tag_type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--1)`(const std::string &)` 

## class `alps::VectorXMLHandler` 

```
class alps::VectorXMLHandler
  : public alps::CompositeXMLHandler
```  

### 概要 {#summary-7}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` | 
`public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` | 
`protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 

### 成员 {#members-7}

#### `public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` 

#### `public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` 

#### `protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

## class `alps::XMLAttribute` 

### 概要 {#summary-8}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-xmlattribute--attr)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & attr)` | 
`public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--k)`(const key_type & k)` | 
`public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--kconst-value_type--v)`(const key_type & k,const value_type & v)` | 
`public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--kconst-char--v)`(const key_type & k,const char * v)` | 
`public template<>`  <br/>`inline  `[`XMLAttribute`](#public-template--inline--xmlattributeconst-key_type--kconst-t--v)`(const key_type & k,const T & v)` | 
`public inline key_type & `[`key`](#public-inline-key_type--key)`()` | 
`public inline const key_type & `[`key`](#public-inline-const-key_type--key-const)`() const` | 
`public inline value_type & `[`value`](#public-inline-value_type--value)`()` | 
`public inline const value_type & `[`value`](#public-inline-const-value_type--value-const)`() const` | 
`typedef `[`key_type`](#typedef-key_type) | 
`typedef `[`value_type`](#typedef-value_type-1) | 

### 成员 {#members-8}

#### `public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-xmlattribute--attr)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & attr)` 

#### `public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--k)`(const key_type & k)` 

#### `public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--kconst-value_type--v)`(const key_type & k,const value_type & v)` 

#### `public inline  `[`XMLAttribute`](#public-inline--xmlattributeconst-key_type--kconst-char--v)`(const key_type & k,const char * v)` 

#### `public template<>`  <br/>`inline  `[`XMLAttribute`](#public-template--inline--xmlattributeconst-key_type--kconst-t--v)`(const key_type & k,const T & v)` 

#### `public inline key_type & `[`key`](#public-inline-key_type--key)`()` 

#### `public inline const key_type & `[`key`](#public-inline-const-key_type--key-const)`() const` 

#### `public inline value_type & `[`value`](#public-inline-value_type--value)`()` 

#### `public inline const value_type & `[`value`](#public-inline-const-value_type--value-const)`() const` 

#### `typedef `[`key_type`](#typedef-key_type) 

#### `typedef `[`value_type`](#typedef-value_type-1) 

## class `alps::XMLAttributes` 

### 概要 {#summary-9}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`XMLAttributes`](#public-inline--xmlattributes)`()` | 
`public  `[`XMLAttributes`](#public--xmlattributesconst-stdstring--str)`(const std::string & str)` | 
`public inline void `[`clear`](#public-inline-void-clear)`()` | 
`public inline size_type `[`size`](#public-inline-size_type-size-const)`() const` | 
`public inline bool `[`defined`](#public-inline-bool-definedconst-key_type--k-const)`(const key_type & k) const` | 
`public inline value_type & `[`operator[]`](#public-inline-value_type--operatorconst-key_type--k)`(const key_type & k)` | 
`public inline const value_type & `[`operator[]`](#public-inline-const-value_type--operatorconst-key_type--k-const)`(const key_type & k) const` | 
`public inline value_type `[`value_or_default`](#public-inline-value_type-value_or_defaultconst-key_type--kconst-value_type--v-const)`(const key_type & k,const value_type & v) const` | 
`public inline iterator `[`begin`](#public-inline-iterator-begin)`()` | 
`public inline const_iterator `[`begin`](#public-inline-const_iterator-begin-const)`() const` | 
`public inline iterator `[`end`](#public-inline-iterator-end)`()` | 
`public inline const_iterator `[`end`](#public-inline-const_iterator-end-const)`() const` | 
`public void `[`push_back`](#public-void-push_backconst-xmlattribute--attr)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & attr)` | 
`public inline void `[`push_back`](#public-inline-void-push_backconst-key_type--kconst-value_type--v)`(const key_type & k,const value_type & v)` | 
`public inline `[`XMLAttributes`](#class-alpsxmlattributes)` & `[`operator<<`](#public-inline-xmlattributesoperatorconst-xmlattribute--a)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & a)` | 
`public inline `[`XMLAttributes`](#class-alpsxmlattributes)` & `[`operator<<`](#public-inline-xmlattributesoperatorconst-xmlattributes--attr)`(const `[`XMLAttributes`](#class-alpsxmlattributes)` & attr)` | 
`typedef `[`key_type`](#typedef-key_type-1) | 
`typedef `[`value_type`](#typedef-value_type-2) | 
`typedef `[`list_type`](#typedef-list_type) | 
`typedef `[`size_type`](#typedef-size_type) | 
`typedef `[`iterator`](#typedef-iterator) | 
`typedef `[`const_iterator`](#typedef-const_iterator) | 

### 成员 {#members-9}

#### `public inline  `[`XMLAttributes`](#public-inline--xmlattributes)`()` 

#### `public  `[`XMLAttributes`](#public--xmlattributesconst-stdstring--str)`(const std::string & str)` 

#### `public inline void `[`clear`](#public-inline-void-clear)`()` 

#### `public inline size_type `[`size`](#public-inline-size_type-size-const)`() const` 

#### `public inline bool `[`defined`](#public-inline-bool-definedconst-key_type--k-const)`(const key_type & k) const` 

#### `public inline value_type & `[`operator[]`](#public-inline-value_type--operatorconst-key_type--k)`(const key_type & k)` 

#### `public inline const value_type & `[`operator[]`](#public-inline-const-value_type--operatorconst-key_type--k-const)`(const key_type & k) const` 

#### `public inline value_type `[`value_or_default`](#public-inline-value_type-value_or_defaultconst-key_type--kconst-value_type--v-const)`(const key_type & k,const value_type & v) const` 

#### `public inline iterator `[`begin`](#public-inline-iterator-begin)`()` 

#### `public inline const_iterator `[`begin`](#public-inline-const_iterator-begin-const)`() const` 

#### `public inline iterator `[`end`](#public-inline-iterator-end)`()` 

#### `public inline const_iterator `[`end`](#public-inline-const_iterator-end-const)`() const` 

#### `public void `[`push_back`](#public-void-push_backconst-xmlattribute--attr)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & attr)` 

#### `public inline void `[`push_back`](#public-inline-void-push_backconst-key_type--kconst-value_type--v)`(const key_type & k,const value_type & v)` 

#### `public inline `[`XMLAttributes`](#class-alpsxmlattributes)` & `[`operator<<`](#public-inline-xmlattributesoperatorconst-xmlattribute--a)`(const `[`XMLAttribute`](#class-alpsxmlattribute)` & a)` 

#### `public inline `[`XMLAttributes`](#class-alpsxmlattributes)` & `[`operator<<`](#public-inline-xmlattributesoperatorconst-xmlattributes--attr)`(const `[`XMLAttributes`](#class-alpsxmlattributes)` & attr)` 

#### `typedef `[`key_type`](#typedef-key_type-1) 

#### `typedef `[`value_type`](#typedef-value_type-2) 

#### `typedef `[`list_type`](#typedef-list_type) 

#### `typedef `[`size_type`](#typedef-size_type) 

#### `typedef `[`iterator`](#typedef-iterator) 

#### `typedef `[`const_iterator`](#typedef-const_iterator) 

## class `alps::XMLHandlerBase` 

### 概要 {#summary-10}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` | 
`public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` | 
`public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` | 
`public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` | 

### 成员 {#members-10}

#### `public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` 

#### `public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` 

#### `public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` 

#### `public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` 

## class `alps::XMLParser` 

### 概要 {#summary-11}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` | 
`public  `[`~XMLParser`](#public--xmlparser)`()` | 
`public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` | 
`public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` | 
`public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` | 

### 成员 {#members-11}

#### `public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` 

#### `public  `[`~XMLParser`](#public--xmlparser)`()` 

#### `public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` 

#### `public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` 

#### `public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` 

## struct `alps::XMLTag` 

用于存储 XML 标签内容的结构体

### 概要 {#summary-12}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name) | 标签名
`public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) | 属性
`public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) | 标签的类型
`public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` | 若该标签是注释则返回 true。
`public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` | 若该标签是处理指令则返回 true。
`public inline bool `[`is_element`](#public-inline-bool-is_element)`()` | 若该标签是 XML 元素的开始标签或结束标签则返回 true。
[`enum`（匿名）](#enum-) | 

### 成员 {#members-12}

#### `public std::string `[`name`](#public-stdstring-name) 

标签名

#### `public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) 

属性

#### `public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) {#public-enum-alpsxmltag-type}

标签的类型

#### `public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` 

若该标签是注释则返回 true。

#### `public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` 

若该标签是处理指令则返回 true。

#### `public inline bool `[`is_element`](#public-inline-bool-is_element)`()` 

若该标签是 XML 元素的开始标签或结束标签则返回 true。

#### 匿名 `enum` {#enum-}

 值                         | 说明                                
--------------------------------|---------------------------------------------
OPENING            | 
CLOSING            | 
SINGLE            | 
COMMENT            | 
PROCESSING            | 

## namespace `alps::detail` 

### 概要 {#summary-13}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)`            | 读取用双引号 " 括起来的字符串。
`public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)`            | 读取任意合法的 XML 标签名或属性名。
`public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)`            | 解析一个 XML 属性。
`public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)`            | 解析起始的 < 和标签名。
`public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)`            | 检查标签的结束符 >。
`public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)`            | 检查标签的结束符 />。
`public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)`            | 跳过 XML 注释或处理指令。
`public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)`            | 
`struct `[`alps::detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value) | 
`struct `[`alps::detail::end_tag_t`](#struct-alpsdetailend_tag_t) | 
`struct `[`alps::detail::header_t`](#struct-alpsdetailheader_t) | 
`struct `[`alps::detail::pi_t`](#struct-alpsdetailpi_t) | 
`struct `[`alps::detail::start_tag_t`](#struct-alpsdetailstart_tag_t) | 
`struct `[`alps::detail::stylesheet_t`](#struct-alpsdetailstylesheet_t) | 

### 成员 {#members-13}

#### `public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)` 

读取用双引号 " 括起来的字符串。

#### `public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)` 

读取任意合法的 XML 标签名或属性名。

#### `public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)` 

解析一个 XML 属性。

#### `public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)` 

解析起始的 < 和标签名。

#### `public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)` 

检查标签的结束符 >。

#### `public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)` 

检查标签的结束符 />。

#### `public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)` 

跳过 XML 注释或处理指令。

#### `public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)` 

## struct `alps::detail::attribute_t` 

### 概要 {#summary-14}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) | 
`public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` | 

### 成员 {#members-14}

#### `public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) 

#### `public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` 

## struct `alps::detail::end_tag_t` 

### 概要 {#summary-15}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-1) | 
`public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` | 

### 成员 {#members-15}

#### `public std::string `[`name`](#public-stdstring-name-1) 

#### `public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::header_t` 

### 概要 {#summary-16}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`version`](#public-stdstring-version) | 
`public std::string `[`encoding`](#public-stdstring-encoding) | 
`public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` | 

### 成员 {#members-16}

#### `public std::string `[`version`](#public-stdstring-version) 

#### `public std::string `[`encoding`](#public-stdstring-encoding) 

#### `public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` 

## struct `alps::detail::pi_t` 

```
struct alps::detail::pi_t
  : public alps::detail::start_tag_t
```  

### 概要 {#summary-17}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` | 

### 成员 {#members-17}

#### `public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::start_tag_t` 

### 概要 {#summary-18}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-2) | 
`public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` | 

### 成员 {#members-18}

#### `public std::string `[`name`](#public-stdstring-name-2) 

#### `public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::stylesheet_t` 

### 概要 {#summary-19}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public std::string `[`url`](#public-stdstring-url) | 
`public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` | 

### 成员 {#members-19}

#### `public std::string `[`url`](#public-stdstring-url) 

#### `public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` 

## namespace `alps::xml` 

### 概要 {#summary-20}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`enum `[`tag_type`](#enum-tag_type)            | 

### 成员 {#members-20}

#### `enum `[`tag_type`](#enum-tag_type) 

 值                         | 说明                                
--------------------------------|---------------------------------------------
element            | 
processing_instruction            | 
stylesheet            | 

## namespace `std` 

### 概要 {#summary-21}

 成员                        | 说明                                
--------------------------------|---------------------------------------------
`public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)`            | 

### 成员 {#members-21}

#### `public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)` 

