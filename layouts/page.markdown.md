# {{ .Title | replaceRE "\n" " " }}

{{ partial "ai/markdown.html" . }}
