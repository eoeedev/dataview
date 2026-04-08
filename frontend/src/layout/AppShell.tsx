import { cn } from '@/lib/cn'
import { useUiStore } from '@/app/store/ui'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'
import { Outlet } from 'react-router-dom'
import { WorkspaceTabs } from '@/features/dataViews/WorkspaceTabs'
import { useWorkspaceStore } from '@/app/store/workspace'

export function AppShell() {
  const sidebarOpen = useUiStore((s) => s.sidebarOpen)
  const activeTabKey = useWorkspaceStore((s) => s.activeTabKey)

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      <Topbar />
      <div className="flex flex-1 overflow-hidden pt-14">
        <Sidebar open={sidebarOpen} />

        <main
          className={cn(
            'flex flex-col flex-1 overflow-hidden transition-all duration-200',
            sidebarOpen ? 'ml-60' : 'ml-0'
          )}
        >
          {/* 워크스페이스 탭 */}
          <WorkspaceTabs />

          {/* 페이지 콘텐츠 — 탭이 비활성일 때만 보임 (항상 렌더해 라우터 상태 유지) */}
          <div className={activeTabKey ? 'hidden' : 'flex-1 overflow-auto p-6'}>
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
