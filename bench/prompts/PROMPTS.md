# Prompt sources

`evidence.txt` (B.1), `author.txt` (B.1), `delivery.txt` (B.2) and `interface_note.txt` (B.2, interface memory) are
taken from Appendix B of "Do Coding Agents Reuse Existing Code or Reinvent the Wheel?" (Dongsheng Ma, Sizhe Wang et al.,
arXiv:2609.35357), licensed CC BY 4.0. Text is verbatim except the edits below.

Edits (all via `str.format` placeholders):
- `evidence.txt`: `{repo_name}`, `{round_ctx}`, `{collected}`, `{current_block}`, `{menu}`, `{lo}`, `{hi}`; the JSON example's
  braces are doubled (`{{ }}`).
- `author.txt`: `{nfun}` replaces the function count. The paper's "Inputs" (evidence pack, direction, layout, previous
  artifacts) have no placeholder; the caller appends them after this text.
- `delivery.txt`: `{workdir}`, `{requirement}`, `{submit_to}`, `{module}`.
- `interface_note.txt`: only the header sentence is kept; the per-round entries of the paper's example are replaced by
  one `{rounds}` placeholder that the caller fills with the rendered entries.
