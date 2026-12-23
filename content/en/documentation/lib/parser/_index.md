---
title: ALPS/Parser Library
description: "ALPS Parser Library"
weight: 5
---


## Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`namespace `[`alps`](#namespace-alps) | 
`namespace `[`alps::detail`](#namespace-alpsdetail) | 
`namespace `[`alps::xml`](#namespace-alpsxml) | 
`namespace `[`std`](#namespace-std) | 

## namespace `alps` 


### Members

#### `public std::string `[`parse_identifier`](#public-stdstring-parse_identifierstdistream--in)`(std::istream & in)` 

reads an XML tag or attribute name from a `std::istream`

#### `public std::string `[`parse_parameter_name`](#public-stdstring-parse_parameter_namestdistream--in)`(std::istream & in)` 

reads an ALPS parameter name from a `std::istream`

valid characters, in addition to those in an XML identifier, are `'`, and additionally any arbitrary sequence of characters (including whitespace) surrounded by `[ ... ]` characters, such as in `MEASURE[Staggered Magnetization^2]`.

#### `public std::string `[`read_until`](#public-stdstring-read_untilstdistream--inchar-end)`(std::istream & in,char end)` 

reads until the next occurrence of the character *end*. It throws `std::runtime_error` if the end of the stream is reached first.

#### Parameters
* `in` the stream to be read 

* `end` the character until which should be read 

#### Returns
string containing the characters read, excluding leading and trailing whitespace and excluding the terminating character *end*.

#### `public ALPS_DECL void `[`check_character`](#public-alps_decl-void-check_characterstdistream--inchar-cconst-stdstring--err)`(std::istream & in,char c,const std::string & err)` 

checks that the next non-whitespace character read from the stream is *c*.

#### Parameters
* `in` the stream to be read 

* `c` the character that should be read 

* `err` the error message to be used if the next character is not *c*. 

#### Exceptions
* `std::runtime_error(err)` if the next character is not *c*.

Reads the next character (skipping white space) and checks if it is the same as the character passed as argument *c* and throws a `std::runtime_error` otherwise.

#### `public `[`XMLTag`](#struct-alpsxmltag)` `[`parse_tag`](#public-xmltag-parse_tagstdistream--inbool-skip_comments)`(std::istream & in,bool skip_comments)` 

parses an XML tag

#### Parameters
* `in` the stream to be read 

* `skip_comments` if true, the function skips any comments or processing instructions while parsing 

#### Returns
an [`XMLTag`](#struct-alpsxmltag) structure containing information about the tag

#### `public std::string `[`parse_content`](#public-stdstring-parse_contentstdistream--in)`(std::istream & in)` 

reads the contents of an element, until the first < character found

#### `public void `[`skip_element`](#public-void-skip_elementstdistream--inconst-xmltag--tag)`(std::istream & in,const `[`XMLTag`](#struct-alpsxmltag)` & tag)` 

skips an XML element

#### Parameters
* `in` the stream to be read 

* `tag` the opening tag of the element to be skipped. The function reads until it finds the closing tag corresponding to the *tag* passed as argument.

#### `public void `[`check_tag`](#public-void-check_tagstdistream--inconst-stdstring--name)`(std::istream & in,const std::string & name)` 

checks whether the next tag in the XML file has the given name

#### Parameters
* `in` the stream to be read 

* `name` the name of the expected tag 

#### Exceptions
* `std::runtime_error` if the next tag read from the stream *in* does not have the name given by the argument *name*.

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

given the name of an XSLT file, return the full path

The default behavior is to just return the file name

If the environment variable ALPS_XSLT_PATH is set, the contents of ALPS_XSLT_PATH are used instead of the default path.

#### `public ALPS_DECL std::string `[`search_xml_library_path`](#public-alps_decl-stdstring-search_xml_library_pathconst-stdstring--file)`(const std::string & file)` 

returns the full path to the specified XML file and checks whether the file exists.

The function prepends the path to the ALPS XML/XSLT library directory to the specified filename. 
#### Exceptions
* `std::runtime_error` if the file does not exist in the ALPS XML/XSLT library directory.

#### `public ALPS_DECL void `[`copy_stylesheet`](#public-alps_decl-void-copy_stylesheetboostfilesystempath-const--dir)`(boost::filesystem::path const & dir)` 

copies the ALPS.xsl stylesheet to the specified directory

This function copies the ALPS.xsl stylesheet to the specified directory. The function does not overwrite an already existing file with the name ALPS.xsl

## class `alps::CompositeXMLHandler` 

```
class alps::CompositeXMLHandler
  : public alps::XMLHandlerBase
```  

### Summary

 Members                        | Descriptions                                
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

### Members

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

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` | 

### Members

#### `public inline  `[`DummyXMLHandler`](#public-inline--dummyxmlhandlerconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes-xmltag_type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` &,xml::tag_type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type)`(const std::string &,xml::tag_type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring-)`(const std::string &)` 

## class `alps::oxstream` 

### Summary

 Members                        | Descriptions                                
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

### Members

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

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`PrintXMLHandler`](#public-inline--printxmlhandlerstdostream--os)`(std::ostream & os)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text)`(const std::string & text)` | 

### Members

#### `public inline  `[`PrintXMLHandler`](#public-inline--printxmlhandlerstdostream--os)`(std::ostream & os)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text)`(const std::string & text)` 

## class `alps::SimpleXMLHandler` 

```
class alps::SimpleXMLHandler
  : public alps::XMLHandlerBase
```  

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`SimpleXMLHandler`](#public-inline--simplexmlhandlerconst-stdstring--basenamet--valconst-stdstring--attr)`(const std::string & basename,T & val,const std::string & attr)` | 
`public inline virtual  `[`~SimpleXMLHandler`](#public-inline-virtual--simplexmlhandler)`()` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type-1)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring--namexmltag_type-type-1)`(const std::string & name,xml::tag_type type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--text-1)`(const std::string & text)` | 
`typedef `[`value_type`](#typedef-value_type) | 

### Members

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

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`StylesheetXMLHandler`](#public-inline--stylesheetxmlhandlerstdstring--style)`(std::string & style)` | 
`public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes--attributesxmltag_type-type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type-1)`(const std::string &,xml::tag_type)` | 
`public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--1)`(const std::string &)` | 

### Members

#### `public inline  `[`StylesheetXMLHandler`](#public-inline--stylesheetxmlhandlerstdstring--style)`(std::string & style)` 

#### `public inline virtual void `[`start_element`](#public-inline-virtual-void-start_elementconst-stdstring-const-xmlattributes--attributesxmltag_type-type)`(const std::string &,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public inline virtual void `[`end_element`](#public-inline-virtual-void-end_elementconst-stdstring-xmltag_type-1)`(const std::string &,xml::tag_type)` 

#### `public inline virtual void `[`text`](#public-inline-virtual-void-textconst-stdstring--1)`(const std::string &)` 

## class `alps::VectorXMLHandler` 

```
class alps::VectorXMLHandler
  : public alps::CompositeXMLHandler
```  

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` | 
`public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` | 
`protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 

### Members

#### `public inline  `[`VectorXMLHandler`](#public-inline--vectorxmlhandlerconst-stdstring--basenamec--contt--valh--handler)`(const std::string & basename,C & cont,T & val,H & handler)` 

#### `public inline virtual  `[`~VectorXMLHandler`](#public-inline-virtual--vectorxmlhandler)`()` 

#### `protected inline virtual void `[`end_child`](#protected-inline-virtual-void-end_childconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

## class `alps::XMLAttribute` 

### Summary

 Members                        | Descriptions                                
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

### Members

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

### Summary

 Members                        | Descriptions                                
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

### Members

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

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` | 
`public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` | 
`public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` | 
`public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` | 
`public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` | 
`public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` | 
`public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` | 

### Members

#### `public inline  `[`XMLHandlerBase`](#public-inline--xmlhandlerbaseconst-stdstring--basename)`(const std::string & basename)` 

#### `public inline virtual  `[`~XMLHandlerBase`](#public-inline-virtual--xmlhandlerbase)`()` 

#### `public inline void `[`set_basename`](#public-inline-void-set_basenameconst-stdstring-)`(const std::string &)` 

#### `public inline std::string `[`basename`](#public-inline-stdstring-basename-const)`() const` 

#### `public void `[`start_element`](#public-void-start_elementconst-stdstring--nameconst-xmlattributes--attributesxmltag_type-type)`(const std::string & name,const `[`XMLAttributes`](#class-alpsxmlattributes)` & attributes,xml::tag_type type)` 

#### `public void `[`end_element`](#public-void-end_elementconst-stdstring--namexmltag_type-type)`(const std::string & name,xml::tag_type type)` 

#### `public void `[`text`](#public-void-textconst-stdstring--text)`(const std::string & text)` 

## class `alps::XMLParser` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` | 
`public  `[`~XMLParser`](#public--xmlparser)`()` | 
`public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` | 
`public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` | 
`public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` | 

### Members

#### `public  `[`XMLParser`](#public--xmlparserxmlhandlerbase-)`(`[`XMLHandlerBase`](#class-alpsxmlhandlerbase)` &)` 

#### `public  `[`~XMLParser`](#public--xmlparser)`()` 

#### `public void `[`parse`](#public-void-parsestdistream--is)`(std::istream & is)` 

#### `public void `[`parse`](#public-void-parseconst-stdstring--file)`(const std::string & file)` 

#### `public void `[`parse`](#public-void-parseconst-boostfilesystempath--file)`(const boost::filesystem::path & file)` 

## struct `alps::XMLTag` 

a struct to store the contents of an XML tag

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name) | the name of the tag
`public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) | the attributes
`public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) | the type of the tag
`public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` | returns true if the tag is a comment
`public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` | returns true if the tag is a processing instruction
`public inline bool `[`is_element`](#public-inline-bool-is_element)`()` | returns true if the tag is an opening or closing tag of an XML element
[`enum` (unnamed)](#enum-) | 

### Members

#### `public std::string `[`name`](#public-stdstring-name) 

the name of the tag

#### `public `[`XMLAttributes`](#class-alpsxmlattributes)` `[`attributes`](#public-xmlattributes-attributes) 

the attributes

#### `public `[`enum`](#enum-)` `[`type`](#public-enum-alpsxmltag-type) {#public-enum-alpsxmltag-type}

the type of the tag

#### `public inline bool `[`is_comment`](#public-inline-bool-is_comment)`()` 

returns true if the tag is a comment

#### `public inline bool `[`is_processing`](#public-inline-bool-is_processing)`()` 

returns true if the tag is a processing instruction

#### `public inline bool `[`is_element`](#public-inline-bool-is_element)`()` 

returns true if the tag is an opening or closing tag of an XML element

#### Unnamed `enum` {#enum-}

 Values                         | Descriptions                                
--------------------------------|---------------------------------------------
OPENING            | 
CLOSING            | 
SINGLE            | 
COMMENT            | 
PROCESSING            | 

## namespace `alps::detail` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)`            | reads a string, enclosed in double quotes "
`public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)`            | reads any legal XML tag or attribute name
`public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)`            | parses an XML attribute
`public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)`            | parses the opening < and the name of a tag
`public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)`            | checks for a closing > of a tag
`public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)`            | checks for a closing /> of a tag
`public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)`            | skips over an XML comment or processing instruction
`public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)`            | 
`struct `[`alps::detail::attribute_t`](#public-template--inline-detailattribute_t-attributeconst-stdstring--nameconst-t--value) | 
`struct `[`alps::detail::end_tag_t`](#struct-alpsdetailend_tag_t) | 
`struct `[`alps::detail::header_t`](#struct-alpsdetailheader_t) | 
`struct `[`alps::detail::pi_t`](#struct-alpsdetailpi_t) | 
`struct `[`alps::detail::start_tag_t`](#struct-alpsdetailstart_tag_t) | 
`struct `[`alps::detail::stylesheet_t`](#struct-alpsdetailstylesheet_t) | 

### Members

#### `public std::string `[`parse_string`](#public-stdstring-parse_stringstdistream--in)`(std::istream & in)` 

reads a string, enclosed in double quotes "

#### `public std::string `[`xml_parse_name`](#public-stdstring-xml_parse_namestdistream--in)`(std::istream & in)` 

reads any legal XML tag or attribute name

#### `public void `[`xml_read_attribute`](#public-void-xml_read_attributestdistream--instdstring--namestdstring--value)`(std::istream & in,std::string & name,std::string & value)` 

parses an XML attribute

#### `public std::string `[`xml_read_tag`](#public-stdstring-xml_read_tagstdistream--in)`(std::istream & in)` 

parses the opening < and the name of a tag

#### `public void `[`xml_close_tag`](#public-void-xml_close_tagstdistream--in)`(std::istream & in)` 

checks for a closing > of a tag

#### `public void `[`xml_close_single_tag`](#public-void-xml_close_single_tagstdistream--in)`(std::istream & in)` 

checks for a closing /> of a tag

#### `public void `[`skip_comment`](#public-void-skip_commentstdistream--inbool-processing)`(std::istream & in,bool processing)` 

skips over an XML comment or processing instruction

#### `public inline bool `[`is_identifier_char`](#public-inline-bool-is_identifier_charchar-c)`(char c)` 

## struct `alps::detail::attribute_t` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) | 
`public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` | 

### Members

#### `public `[`XMLAttribute`](#class-alpsxmlattribute)` `[`attr`](#public-xmlattribute-attr) 

#### `public template<>`  <br/>`inline  `[`attribute_t`](#public-template--inline--attribute_tconst-stdstring--nconst-t--v)`(const std::string & n,const T & v)` 

## struct `alps::detail::end_tag_t` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-1) | 
`public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` | 

### Members

#### `public std::string `[`name`](#public-stdstring-name-1) 

#### `public inline  `[`end_tag_t`](#public-inline--end_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::header_t` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`version`](#public-stdstring-version) | 
`public std::string `[`encoding`](#public-stdstring-encoding) | 
`public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` | 

### Members

#### `public std::string `[`version`](#public-stdstring-version) 

#### `public std::string `[`encoding`](#public-stdstring-encoding) 

#### `public inline  `[`header_t`](#public-inline--header_tconst-stdstring--enc)`(const std::string & enc)` 

## struct `alps::detail::pi_t` 

```
struct alps::detail::pi_t
  : public alps::detail::start_tag_t
```  

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` | 

### Members

#### `public inline  `[`pi_t`](#public-inline--pi_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::start_tag_t` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`name`](#public-stdstring-name-2) | 
`public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` | 

### Members

#### `public std::string `[`name`](#public-stdstring-name-2) 

#### `public inline  `[`start_tag_t`](#public-inline--start_tag_tconst-stdstring--n)`(const std::string & n)` 

## struct `alps::detail::stylesheet_t` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public std::string `[`url`](#public-stdstring-url) | 
`public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` | 

### Members

#### `public std::string `[`url`](#public-stdstring-url) 

#### `public inline  `[`stylesheet_t`](#public-inline--stylesheet_tconst-stdstring--n)`(const std::string & n)` 

## namespace `alps::xml` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`enum `[`tag_type`](#enum-tag_type)            | 

### Members

#### `enum `[`tag_type`](#enum-tag_type) 

 Values                         | Descriptions                                
--------------------------------|---------------------------------------------
element            | 
processing_instruction            | 
stylesheet            | 

## namespace `std` 

### Summary

 Members                        | Descriptions                                
--------------------------------|---------------------------------------------
`public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)`            | 

### Members

#### `public inline `[`alps::oxstream`](#class-alpsoxstream)` & `[`endl`](#public-inline-alpsoxstreamendlalpsoxstream--oxs)`(`[`alps::oxstream`](#class-alpsoxstream)` & oxs)` 

