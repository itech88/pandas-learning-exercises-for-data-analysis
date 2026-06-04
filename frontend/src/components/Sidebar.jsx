import { TRACKS, ALL_LESSONS } from '../data/lessonManifest'

export default function Sidebar({ currentId, onSelect, isComplete }) {
  const total = ALL_LESSONS.length
  const done = ALL_LESSONS.filter(l => isComplete(l.id)).length

  return (
    <aside className="flex flex-col bg-[#161b22] border-r border-[#30363d] w-64 shrink-0 overflow-y-auto">
      {/* Header */}
      <div className="px-4 py-4 border-b border-[#30363d]">
        <div className="text-[#e6edf3] font-semibold text-sm mb-1">pandas.learn</div>
        <div className="flex items-center gap-2">
          <div className="flex-1 bg-[#21262d] rounded-full h-1.5">
            <div
              className="bg-[#3fb950] h-1.5 rounded-full transition-all"
              style={{ width: `${(done / total) * 100}%` }}
            />
          </div>
          <span className="text-[#8b949e] text-xs shrink-0">{done}/{total}</span>
        </div>
      </div>

      {/* Tracks */}
      <nav className="flex-1 py-3">
        {TRACKS.map(track => (
          <div key={track.id} className="mb-4">
            <div
              className="px-4 py-1.5 text-xs font-semibold uppercase tracking-wider"
              style={{ color: track.color }}
            >
              {track.label}
            </div>
            {track.lessons.map(lesson => {
              const active = lesson.id === currentId
              const complete = isComplete(lesson.id)
              return (
                <button
                  key={lesson.id}
                  onClick={() => onSelect(lesson.id)}
                  className={`w-full flex items-center gap-2.5 px-4 py-2 text-left text-sm transition-colors
                    ${active
                      ? 'bg-[#1c2128] text-[#e6edf3]'
                      : 'text-[#8b949e] hover:bg-[#1c2128] hover:text-[#c9d1d9]'
                    }`}
                >
                  {/* Completion dot */}
                  <span className="shrink-0 w-2 h-2 rounded-full" style={{
                    background: complete ? track.color : active ? '#30363d' : '#21262d',
                    border: active && !complete ? `1px solid ${track.color}` : 'none',
                  }} />
                  <span className="truncate">{lesson.title}</span>
                </button>
              )
            })}
          </div>
        ))}
      </nav>
    </aside>
  )
}
