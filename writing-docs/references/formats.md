# formats

Load for format conversion, slide structure, and diagrams.

## conversion with pandoc

```bash
pandoc README.md -o README.html --standalone --toc
pandoc notes.md -o notes.docx --reference-doc=template.docx
pandoc paper.md -o paper.pdf --pdf-engine=xelatex
pandoc page.html -f html -t gfm -o page.md
```

- Use `--standalone` for full HTML or LaTeX documents; otherwise the output lacks the head and styles.
- Convert from the source, not from a converted copy. A round trip through Word loses tables, comments and structure.
- A reference document preserves brand fonts, margins and styles; default output looks like a draft.
- Check the result visually: a PDF with a missing font shows boxes, a table can overflow, and images may be missing. An exit code of 0 proves little.
- For editable Word or shared documents, use the dedicated docx or docs skills rather than hand-rolled conversion.

## slides: structure, not decoration

A deck is an argument in order. If it will be read rather than presented, it is a document: write prose instead.

```
1 Title     the claim, not the topic ("Export cuts close from 6h to 2h")
2 Problem   one number, one sentence, why it matters
3 Evidence  the chart or example; one line saying what to see
4 Options   what else was considered, one line each, with the trade-off
5 Ask       the decision, the owner, the date
```

- One idea per slide; the title carries the point; minimal text, large enough to read from the back of the room.
- Every chart has a title that states the takeaway, labelled axes with units, and the source.
- Put detail in the appendix or speaker notes, not on the slide.
- The ask appears on the last slide and in the message that carries the deck.
- For the file format itself (pptx or a slide artifact), use the matching skill.

## diagrams

One idea per diagram. Label nodes and edges directly instead of using a legend. Use consistent shapes for consistent meanings and a left-to-right or top-to-bottom flow. Keep the source (Mermaid, PlantUML, a drawing file) committed next to the rendered image so it can be updated. Remove everything that does not support the point. Add alt text describing what the diagram shows.

## tables and structured content

Use tables for lookup and comparison across the same dimensions; use prose for reasoning; use lists for parallel items or sequential steps. Keep cells short. Put units in headers. Sort by something meaningful. Do not use a table to lay out a page.

## code blocks and commands

Specify the language for highlighting. Show commands without a leading prompt character so they can be copied. Show expected output separately. Keep lines short enough to avoid horizontal scrolling where possible. Mark placeholders clearly (`<your-token>`) and never include real secrets.
