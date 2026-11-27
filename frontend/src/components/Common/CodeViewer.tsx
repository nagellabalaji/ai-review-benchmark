import React from 'react';

interface CodeViewerProps {
  code: string;
  filename?: string;
  highlightLine?: number;
  maxHeight?: string;
}

export const CodeViewer: React.FC<CodeViewerProps> = ({
  code,
  filename,
  highlightLine,
  maxHeight = 'max-h-96',
}) => {
  const lines = code.split('\n');

  return (
    <div className="rounded-lg overflow-hidden border border-gray-800 bg-[#0d1117] font-mono text-xs">
      {filename && (
        <div className="px-4 py-2 bg-[#161b22] border-b border-gray-800 flex items-center justify-between text-gray-400">
          <span className="font-mono">{filename}</span>
          <span className="text-[10px] text-gray-500 uppercase">Unified Diff / Source</span>
        </div>
      )}
      <div className={`overflow-auto p-2 ${maxHeight}`}>
        <table className="w-full border-collapse">
          <tbody>
            {lines.map((line, idx) => {
              const lineNum = idx + 1;
              const isHighlighted = highlightLine === lineNum;
              const isAddition = line.startsWith('+') && !line.startsWith('+++');
              const isDeletion = line.startsWith('-') && !line.startsWith('---');

              let rowBg = '';
              let textColor = 'text-gray-300';

              if (isHighlighted) {
                rowBg = 'bg-amber-500/15 border-l-2 border-amber-400';
              } else if (isAddition) {
                rowBg = 'bg-emerald-950/30';
                textColor = 'text-emerald-300';
              } else if (isDeletion) {
                rowBg = 'bg-rose-950/30';
                textColor = 'text-rose-300';
              }

              return (
                <tr key={idx} className={`${rowBg} hover:bg-gray-800/40 transition-colors`}>
                  <td className="w-10 pr-3 text-right select-none text-gray-600 border-r border-gray-800/60 font-mono text-[11px]">
                    {lineNum}
                  </td>
                  <td className={`pl-3 whitespace-pre font-mono ${textColor}`}>{line || ' '}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
