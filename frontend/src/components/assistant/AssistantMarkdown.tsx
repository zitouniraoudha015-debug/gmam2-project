import type { Root, Text, Link } from 'mdast';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { SKIP, visit } from 'unist-util-visit';

const citationPrefix = '#wattan-citation-';

function remarkCitations(numbers: ReadonlySet<number>) {
  return () => (tree: Root) => {
    visit(tree, (node, index, parent) => {
      if (node.type === 'link' || node.type === 'linkReference' || node.type === 'image') return SKIP;
      if (node.type !== 'text' || index == null || !parent) return;

      const replacements: (Text | Link)[] = [];
      let offset = 0;
      for (const match of node.value.matchAll(/\[C\d+(?:\s*,\s*C\d+)*\]/g)) {
        const group = (match[0].match(/\d+/g) ?? []).map(Number);
        if (!group.every((number) => numbers.has(number))) continue;
        if (offset < match.index) replacements.push({ type: 'text', value: node.value.slice(offset, match.index) });
        for (const number of group) {
          replacements.push({ type: 'link', url: `${citationPrefix}${number}`, children: [{ type: 'text', value: `C${number}` }] });
        }
        offset = match.index + match[0].length;
      }

      if (offset === 0) return;
      if (offset < node.value.length) replacements.push({ type: 'text', value: node.value.slice(offset) });
      parent.children.splice(index, 1, ...replacements);
      return [SKIP, index + replacements.length];
    });
  };
}

export default function AssistantMarkdown({ content, sourceNumbers = [], onCite }: {
  content: string;
  sourceNumbers?: number[];
  onCite?: (number: number) => void;
}) {
  const numbers = new Set(sourceNumbers);
  return (
    <div className="chat-answer" dir="auto">
      <Markdown
        skipHtml
        remarkPlugins={[remarkGfm, remarkCitations(numbers)]}
        components={{
          a: ({ href, children }) => {
            if (!href) return <span>{children}</span>;
            if (href.startsWith(citationPrefix)) {
              const number = Number(href.slice(citationPrefix.length));
              return numbers.has(number) && onCite
                ? <button type="button" className="chat-cite" onClick={() => onCite(number)} aria-label={`Show source ${number}`}>{number}</button>
                : <span>{children}</span>;
            }
            return <a href={href} target="_blank" rel="noreferrer">{children}</a>;
          },
          img: ({ alt }) => alt ? <span>{alt}</span> : null,
          table: ({ children }) => (
            <div className="chat-table-scroll" role="region" aria-label="Answer table" tabIndex={0}>
              <table>{children}</table>
            </div>
          ),
        }}
      >
        {content}
      </Markdown>
    </div>
  );
}
