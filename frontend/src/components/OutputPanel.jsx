export default function OutputPanel({ result, loading }) {
  if (loading) {
    return (
      <div className="bg-[#0d1117] border border-[#30363d] rounded-md p-4 flex items-center gap-2 text-[#8b949e] text-sm">
        <span className="w-3 h-3 border-2 border-[#388bfd] border-t-transparent rounded-full animate-spin" />
        Running…
      </div>
    )
  }

  if (!result) return null

  const { stdout, table, error } = result

  return (
    <div className="bg-[#0d1117] border border-[#30363d] rounded-md overflow-hidden text-sm">
      <div className="px-3 py-1.5 bg-[#161b22] border-b border-[#30363d] text-[#8b949e] text-xs font-mono">
        Output
      </div>

      {error && (
        <pre className="p-4 text-[#f85149] font-mono text-xs overflow-x-auto whitespace-pre-wrap">
          {error}
        </pre>
      )}

      {!error && stdout && (
        <pre className="p-4 text-[#c9d1d9] font-mono text-xs overflow-x-auto whitespace-pre-wrap">
          {stdout}
        </pre>
      )}

      {!error && table && (
        <div className="overflow-x-auto">
          <table className="output-table">
            <thead>
              <tr>
                {table.columns.map((col, i) => (
                  <th key={i}>{String(col)}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {table.data.map((row, ri) => (
                <tr key={ri}>
                  {row.map((cell, ci) => (
                    <td key={ci}>{cell === null || cell === undefined ? <span className="text-[#6e7681]">NaN</span> : String(cell)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <div className="px-3 py-1.5 text-[#6e7681] text-xs border-t border-[#21262d]">
            {table.data.length} rows shown {table.data.length === 20 ? '(max 20)' : ''}
          </div>
        </div>
      )}

      {!error && !stdout && !table && (
        <div className="p-4 text-[#6e7681] text-xs italic">No output.</div>
      )}
    </div>
  )
}
