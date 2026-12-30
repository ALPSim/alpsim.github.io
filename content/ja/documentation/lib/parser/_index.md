---
title: "ALPS/Parser ライブラリ"
description: "ALPS パーサーライブラリ"
weight: 5
---


## 概要 {#summary}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`namespace `[`alps`](#namespace-alps) | 
`namespace `[`alps::detail`](#namespace-alpsdetail) | 
`namespace `[`alps::xml`](#namespace-alpsxml) | 
`namespace `[`std`](#namespace-std) | 

## namespace `alps` 


### メンバー {#members}

#### `public std::string `[`parse_identifier`](#public-stdstring-parse_identifierstdistream--in)`(std::istream & in)` 

`std::istream` から XML のタグ名または属性名を読み込みます。

#### `public std::string `[`parse_parameter_name`](#public-stdstring-parse_parameter_namestdistream--in)`(std::istream & in)` 

`std::istream` から ALPS のパラメータ名を読み込みます。

有効な文字は、XML 識別子で使える文字に加えて `'` であり、さらに `[ ... ]` 文字で囲まれた任意の文字列（空白を含む）も使えます。例：`MEASURE[Staggered Magnetization^2]`。

#### `public std::string `[`read_until`](#public-stdstring-read_untilstdistream--inchar-end)`(std::istream & in,char end)` 

次に文字 *end* が現れるまで読み込みます。先にストリームの終端に達した場合は `std::runtime_error` を投げます。

#### パラメータ {#parameters}
* `in` 読み込むストリーム 

* `end` 読み込みを終える文字 

#### 戻り値 {#returns}
読み込んだ文字を含む文字列。先頭と末尾の空白、および終端文字 *end* は含みません。

#### `public ALPS_DECL void `[`check_character`](#public-alps_decl-void-check_characterstdistream--inchar-cconst-stdstring--err)`(std::istream & in,char c,const std::string & err)` 

ストリームから読み込まれる次の（空白以外の）文字が *c* であることをチェックします。

#### パラメータ {#parameters-1}
* `in` 読み込むストリーム 

* `c` 読み込まれるべき文字 

* `err` 次の文字が *c* でない場合に使われるエラーメッセージ。 

#### 例外 {#exceptions}
* `std::runtime_error(err)`：次の文字が *c* でない場合。

次の文字を（空白を読み飛ばして）読み込み、引数 *c* として渡された文字と同じかどうかを調べ、異なる場合は `std::runtime_error` を送出します。

#### `public `[`XMLTag`](#struct-alpsxmltag)` `[`parse_tag`](#public-xmltag-parse_tagstdistream--inbool-skip_comments)`(std::istream & in,bool skip_comments)` 

XML タグを解析します。

#### パラメータ {#parameters-2}
* `in` 読み込むストリーム 

* `skip_comments` true の場合、解析中のコメントや処理命令をすべて読み飛ばします 

#### 戻り値 {#returns-1}
タグの情報を含む [`XMLTag`](#struct-alpsxmltag) 構造体

#### `public std::string `[`parse_content`](#public-stdstring-parse_contentstdistream--in)`(std::istream & in)` 

要素の内容を、最初の < 文字が見つかるまで読み込みます。

#### `public void `[`skip_element`](#public-void-skip_elementstdistream--inconst-xmltag--tag)`(std::istream & in,const `[`XMLTag`](#struct-alpsxmltag)` & tag)` 

XML 要素を読み飛ばします。

#### パラメータ {#parameters-3}
* `in` 読み込むストリーム 

* `tag` 読み飛ばす要素の開始タグ。関数は、引数として渡された *tag* に対応する終了タグが見つかるまで読み込みます。

#### `public void `[`check_tag`](#public-void-check_tagstdistream--inconst-stdstring--name)`(std::istream & in,const std::string & name)` 

XML ファイル中の次のタグが指定された名前を持つかどうかをチェックします。

#### パラメータ {#parameters-4}
* `in` 読み込むストリーム 

* `name` 期待されるタグの名前 

#### 例外 {#exceptions-1}
* `std::runtime_error`：ストリーム *in* から読み込まれた次のタグが、引数 *name* で指定された名前を持たない場合。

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

XSLT ファイルの名前を受け取り、そのフルパスを返します。

デフォルトの動作では、ファイル名をそのまま返します。

環境変数 ALPS_XSLT_PATH が設定されている場合は、デフォルトのパスの代わりに ALPS_XSLT_PATH の内容が使われます。

#### `public ALPS_DECL std::string `[`search_xml_library_path`](#public-alps_decl-stdstring-search_xml_library_pathconst-stdstring--file)`(const std::string & file)` 

指定された XML ファイルへのフルパスを返し、そのファイルが存在するかどうかをチェックします。

この関数は、指定されたファイル名の前に ALPS XML/XSLT ライブラリディレクトリへのパスを付加します。 
#### 例外 {#exceptions-2}
* `std::runtime_error`：ファイルが ALPS XML/XSLT ライブラリディレクトリに存在しない場合。

#### `public ALPS_DECL void `[`copy_stylesheet`](#public-alps_decl-void-copy_stylesheetboostfilesystempath-const--dir)`(boost::filesystem::path const & dir)` 

ALPS.xsl スタイルシートを指定されたディレクトリにコピーします。

この関数は ALPS.xsl スタイルシートを指定されたディレクトリにコピーします。ALPS.xsl という名前のファイルが既に存在する場合は上書きしません。

## class `alps::CompositeXMLHandler` 

```
class alps::CompositeXMLHandler
  : public alps::XMLHandlerBase
```  

### 概要 {#summary-1}

 メンバー                        | 説明                                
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

### メンバー {#members-1}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` | 

### メンバー {#members-2}

#### `public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` 

## class `alps::oxstream` 

### 概要 {#summary-3}

 メンバー                        | 説明                                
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

### メンバー {#members-3}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`PrintXMLHandler`](#public-inline--printxmlhandlerstdostream--os)`(std::ostream & os)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text)`(const std::string & text)` | 

### メンバー {#members-4}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`SimpleXMLHandler`](#public-inline--simplexmlhandlerconst-stdstring--basenamet--valconst-stdstring--attr)`(const std::string & basename,T & val,const std::string & attr)` | 
`public inline virtual  `[`~SimpleXMLHandler`](#public-inline-virtual--simplexmlhandler)`()` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type-1)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type-1)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text-1)`(const std::string & text)` | 
`typedef `[`value_type`](#typedef-value_type) | 

### メンバー {#members-5}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`StylesheetXMLHandler`](#public-inline--stylesheetxmlhandlerstdstring--style)`(std::string & style)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes--attributesxmltag_type-type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type-1)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--1)`(const std::string &)` | 

### メンバー {#members-6}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` | 
`public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` | 
`protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 

### メンバー {#members-7}

#### `public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` 

#### `public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` 

#### `protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

## class `alps::XMLAttribute` 

### 概要 {#summary-8}

 メンバー                        | 説明                                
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

### メンバー {#members-8}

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

 メンバー                        | 説明                                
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

### メンバー {#members-9}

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

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` | 
`public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` | 
`public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` | 
`public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` | 

### メンバー {#members-10}

#### `public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` 

#### `public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` 

#### `public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` 

#### `public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` 

## class `alps::XMLParser` 

### 概要 {#summary-11}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` | 
`public  `[`~XMLParser`](#public--xmlparser)`()` | 
`public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` | 
`public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` | 
`public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` | 

### メンバー {#members-11}

#### `public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` 

#### `public  `[`~XMLParser`](#public--xmlparser)`()` 

#### `public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` 

#### `public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` 

#### `public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` 

## struct `alps::XMLTag` 

XML タグの内容を格納する構造体

### 概要 {#summary-12}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name) | タグの名前
`public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) | 属性
`public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) | タグの種類
`public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` | タグがコメントであれば true を返します。
`public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` | タグが処理命令であれば true を返します。
`public inline bool `[`is_element`](#public-inline-bool-is_element)`()` | タグが XML 要素の開始タグまたは終了タグであれば true を返します。
[`enum`（無名）](#enum-) | 

### メンバー {#members-12}

#### `public std::string `[`name`](#public-stdstring-name) 

タグの名前

#### `public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) 

属性

#### `public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) {#public-enum-alpsxmltag-type}

タグの種類

#### `public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` 

タグがコメントであれば true を返します。

#### `public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` 

タグが処理命令であれば true を返します。

#### `public inline bool `[`is_element`](#public-inline-bool-is_element)`()` 

タグが XML 要素の開始タグまたは終了タグであれば true を返します。

#### 無名の `enum` {#enum-}

 値                         | 説明                                
--------------------------------|---------------------------------------------
OPENING            | 
CLOSING            | 
SINGLE            | 
COMMENT            | 
PROCESSING            | 

## namespace `alps::detail` 

### 概要 {#summary-13}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)`            | 二重引用符 " で囲まれた文字列を読み込みます。
`public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)`            | 有効な XML のタグ名または属性名を読み込みます。
`public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)`            | XML 属性を解析します。
`public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)`            | 開始の < とタグ名を解析します。
`public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)`            | タグを閉じる > をチェックします。
`public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)`            | タグを閉じる /> をチェックします。
`public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)`            | XML のコメントまたは処理命令を読み飛ばします。
`public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)`            | 
`struct `[`alps::detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value) | 
`struct `[`alps::detail::end_tag_t`](#struct-alpsdetailend_tag_t) | 
`struct `[`alps::detail::header_t`](#struct-alpsdetailheader_t) | 
`struct `[`alps::detail::pi_t`](#struct-alpsdetailpi_t) | 
`struct `[`alps::detail::start_tag_t`](#struct-alpsdetailstart_tag_t) | 
`struct `[`alps::detail::stylesheet_t`](#struct-alpsdetailstylesheet_t) | 

### メンバー {#members-13}

#### `public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)` 

二重引用符 " で囲まれた文字列を読み込みます。

#### `public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)` 

有効な XML のタグ名または属性名を読み込みます。

#### `public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)` 

XML 属性を解析します。

#### `public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)` 

開始の < とタグ名を解析します。

#### `public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)` 

タグを閉じる > をチェックします。

#### `public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)` 

タグを閉じる /> をチェックします。

#### `public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)` 

XML のコメントまたは処理命令を読み飛ばします。

#### `public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)` 

## struct `alps::detail::attribute_t` 

### 概要 {#summary-14}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) | 
`public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` | 

### メンバー {#members-14}

#### `public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) 

#### `public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` 

## struct `alps::detail::end_tag_t` 

### 概要 {#summary-15}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-1) | 
`public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` | 

### メンバー {#members-15}

#### `public std::string `[`name`](#public-stdstring-name-1) 

#### `public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::header_t` 

### 概要 {#summary-16}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`version`](#public-stdstring-version) | 
`public std::string `[`encoding`](#public-stdstring-encoding) | 
`public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` | 

### メンバー {#members-16}

#### `public std::string `[`version`](#public-stdstring-version) 

#### `public std::string `[`encoding`](#public-stdstring-encoding) 

#### `public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` 

## struct `alps::detail::pi_t` 

```
struct alps::detail::pi_t
  : public alps::detail::start_tag_t
```  

### 概要 {#summary-17}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` | 

### メンバー {#members-17}

#### `public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::start_tag_t` 

### 概要 {#summary-18}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-2) | 
`public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` | 

### メンバー {#members-18}

#### `public std::string `[`name`](#public-stdstring-name-2) 

#### `public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::stylesheet_t` 

### 概要 {#summary-19}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public std::string `[`url`](#public-stdstring-url) | 
`public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` | 

### メンバー {#members-19}

#### `public std::string `[`url`](#public-stdstring-url) 

#### `public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` 

## namespace `alps::xml` 

### 概要 {#summary-20}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`enum `[`tag_type`](#enum-tag_type)            | 

### メンバー {#members-20}

#### `enum `[`tag_type`](#enum-tag_type) 

 値                         | 説明                                
--------------------------------|---------------------------------------------
element            | 
processing_instruction            | 
stylesheet            | 

## namespace `std` 

### 概要 {#summary-21}

 メンバー                        | 説明                                
--------------------------------|---------------------------------------------
`public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)`            | 

### メンバー {#members-21}

#### `public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)` 

