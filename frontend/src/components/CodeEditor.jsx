import CodeMirror from '@uiw/react-codemirror'
import { python } from '@codemirror/lang-python'
import { oneDark } from '@codemirror/theme-one-dark'

const EXTENSIONS = [python()]

export default function CodeEditor({ value, onChange, onRun }) {
  function handleKeyDown(e) {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault()
      onRun?.()
    }
  }

  return (
    <div onKeyDown={handleKeyDown} className="rounded-md overflow-hidden border border-[#30363d]">
      <CodeMirror
        value={value}
        onChange={onChange}
        extensions={EXTENSIONS}
        theme={oneDark}
        basicSetup={{
          lineNumbers: true,
          highlightActiveLine: true,
          bracketMatching: true,
          autocompletion: true,
        }}
        style={{ fontSize: '14px', minHeight: '120px' }}
      />
    </div>
  )
}
