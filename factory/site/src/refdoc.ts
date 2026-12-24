// A reference (refs/{bead}/ref.md, the standing rules' "When the user must decide") read as a form: the `## N. title`
// sections that list options (`- **A** text`) are decisions; the rest is prose shown before or after them.
import { marked } from 'marked';

export interface Option { key: string; text: string }
export interface Decision { id: string; title: string; bodyMd: string; options: Option[]; recommend: string; recommendMd: string }
export interface RefDoc { title: string; introMd: string; decisions: Decision[]; outroMd: string }

const OPTION = /^\s*[-*]\s+\*\*([A-Z])\*\*[\s:.]*(.*)$/;
const RECOMMEND = /^>\s*(Recommend(?:ed)?\s+\*\*([A-Za-z])\*\*.*)$/;
// Lines that tell the user to type a CLI answer: the form replaces them.
const CLI = /factory answer|^Options:\s*$/;

export function parseRef(md: string): RefDoc {
  const doc: RefDoc = { title: '', introMd: '', decisions: [], outroMd: '' };
  const sections: { head: string; lines: string[] }[] = [{ head: '', lines: [] }];
  for (const line of md.split('\n')) {
    if (!doc.title && line.startsWith('# ')) { doc.title = line.slice(2).trim(); continue; }
    if (line.startsWith('## ')) sections.push({ head: line.slice(3).trim(), lines: [] });
    else if (!CLI.test(line)) sections.at(-1)!.lines.push(line);
  }
  for (const s of sections) {
    const m = /^(\d+[a-z]?)[.):]\s+(.*)$/.exec(s.head);
    const options: Option[] = [];
    const body: string[] = [];
    let recommend = '', recommendMd = '';
    for (const line of s.lines) {
      const o = m ? OPTION.exec(line) : null;
      const r = m ? RECOMMEND.exec(line) : null;
      if (o) options.push({ key: o[1], text: o[2].trim() });
      else if (r) { recommend = r[2].toUpperCase(); recommendMd = r[1]; }
      else body.push(line);
    }
    if (m && options.length >= 2) {
      doc.decisions.push({ id: m[1], title: m[2], bodyMd: body.join('\n').trim(), options,
        recommend: options.some(o => o.key === recommend) ? recommend : '', recommendMd });
    } else {
      const text = (s.head ? `## ${s.head}\n` : '') + s.lines.join('\n');
      if (doc.decisions.length) doc.outroMd += text + '\n'; else doc.introMd += text + '\n';
    }
  }
  return doc;
}

/** Markdown to HTML with relative pictures and links pointed at the bead's reference folder. */
export function renderMd(md: string, base: string): string {
  const html = marked.parse(md, { async: false, gfm: true }) as string;
  return html
    .replace(/(src|href)="(?![a-z]+:|\/|#)([^"]+)"/gi, (_m, attr: string, rel: string) => `${attr}="${base}${rel}"`)
    .replace(/<img ([^>]*?)src="([^"]+)"([^>]*)>/gi, '<a class="shot" href="$2" target="_blank" rel="noopener"><img $1src="$2"$3></a>');
}
