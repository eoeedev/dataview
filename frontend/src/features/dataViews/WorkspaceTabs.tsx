import { cn } from '@/lib/cn'
import { useWorkspaceStore } from '@/app/store/workspace'
import { DataViewTab } from './DataViewTab'

export function WorkspaceTabs() {
  const { tabs, activeTabKey, setActiveTab, closeTab } = useWorkspaceStore()

  if (tabs.length === 0) return null

  // 활성 탭이 있을 때만 flex-1로 공간 차지
  const hasActiveTab = !!activeTabKey

  return (
    <div className={cn('flex flex-col bg-white', hasActiveTab ? 'flex-1 min-h-0' : 'shrink-0')}>
      {/* 탭 헤더 바 */}
      <div className="flex overflow-x-auto items-center px-4 gap-1 border-b border-gray-200 shrink-0">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={cn(
              'group flex items-center gap-2 px-3 py-2.5 text-sm whitespace-nowrap',
              'border-b-2 transition-colors',
              activeTabKey === tab.key
                ? 'border-primary-600 text-primary-700 font-medium'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            )}
          >
            {tab.isLoading && (
              <span className="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin" />
            )}
            <span className="max-w-[140px] truncate">{tab.title}</span>
            <span
              role="button"
              onClick={(e) => {
                e.stopPropagation()
                closeTab(tab.key)
              }}
              className="ml-1 text-gray-400 hover:text-gray-700 opacity-0 group-hover:opacity-100"
            >
              ✕
            </span>
          </button>
        ))}
      </div>

      {/* 활성 탭 내용 — flex-1로 남은 높이 전부 차지 */}
      <div className="flex-1 min-h-0 overflow-hidden">
        {tabs.map((tab) => (
          <div key={tab.key} className={cn('h-full', tab.key === activeTabKey ? 'flex flex-col' : 'hidden')}>
            {tab.type === 'data-view' && <DataViewTab tab={tab} />}
          </div>
        ))}
      </div>
    </div>
  )
}
