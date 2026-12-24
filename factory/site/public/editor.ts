// The rich-text note boxes: a small toolbar over a contenteditable, read back as markdown.

/** The editor's content as markdown: bold, italic, code, lists and line breaks; everything else as plain text. */
function toMarkdown(node: Node): string {
  if (node.nodeType === Node.TEXT_NODE) return node.textContent ?? '';
  if (!(node instanceof HTMLElement)) return '';
  const inner = Array.from(node.childNodes).map(toMarkdown).join('');
  switch (node.tagName) {
    case 'B': case 'STRONG': return inner.trim() ? `**${inner.trim()}**` : '';
    case 'I': case 'EM': return inner.trim() ? `*${inner.trim()}*` : '';
    case 'CODE': return inner ? `\`${inner}\`` : '';
    case 'LI': return `- ${inner.trim()}\n`;
    case 'UL': case 'OL': return `\n${inner}`;
    case 'BR': return '\n';
    case 'DIV': case 'P': return `${inner}\n`;
    default: return inner;
  }
}

export function noteOf(name: string): string {
  const box = document.querySelector<HTMLElement>(`.rt[data-name="${name}"] .box`);
  return box ? toMarkdown(box).replace(/\n{3,}/g, '\n\n').trim() : '';
}

export function wireEditors(): void {
  for (const rt of document.querySelectorAll<HTMLElement>('.rt')) {
    const box = rt.querySelector<HTMLElement>('.box')!;
    for (const btn of rt.querySelectorAll<HTMLButtonElement>('button[data-cmd]')) {
      btn.addEventListener('click', () => {
        box.focus();
        const cmd = btn.dataset.cmd!;
        if (cmd === 'code') {
          const sel = getSelection();
          if (sel && sel.rangeCount && !sel.isCollapsed) {
            const code = document.createElement('code');
            code.textContent = sel.toString();
            const range = sel.getRangeAt(0);
            range.deleteContents();
            range.insertNode(code);
          }
        } else document.execCommand(cmd);
      });
    }
    // Pasted text arrives as plain text: no foreign markup enters a note.
    box.addEventListener('paste', ev => {
      ev.preventDefault();
      document.execCommand('insertText', false, ev.clipboardData?.getData('text/plain') ?? '');
    });
  }
}
