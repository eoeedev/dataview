import { useUiStore } from '@/app/store/ui'

export function Topbar() {
  const toggleSidebar = useUiStore((s) => s.toggleSidebar)

  return (
    <header className="fixed top-0 right-0 left-0 h-14 bg-white border-b border-gray-200 z-20
                       flex items-center px-4 gap-3">
      <button
        onClick={toggleSidebar}
        className="p-1.5 rounded-lg text-gray-500 hover:bg-gray-100"
        title="사이드바 토글"
      >
        ☰
      </button>
      <span className="text-sm font-semibold text-gray-700">Dev Batch Proj</span>
    </header>
  )
}
