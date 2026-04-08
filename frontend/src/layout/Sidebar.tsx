import { cn } from '@/lib/cn'
import { useQuery } from '@tanstack/react-query'
import { NavLink } from 'react-router-dom'
import { dashboardApi } from '@/lib/api'
import { useWorkspaceStore } from '@/app/store/workspace'

interface MenuItem {
  id: string
  name: string
  category: string | null
  menu_order: number
  is_favorite: boolean
}

interface NavItem {
  label: string
  to: string
  icon: string
}

const NAV_ITEMS: NavItem[] = [
  { label: '대시보드', to: '/', icon: '🏠' },
  { label: '접속 정보', to: '/connections', icon: '🔌' },
  { label: '데이터 뷰', to: '/data-catalog', icon: '📊' },
  { label: '배치 작업', to: '/batch-jobs', icon: '⚙️' },
  { label: '실행 로그', to: '/logs', icon: '📋' },
]

export function Sidebar({ open }: { open: boolean }) {
  const { data: menuData } = useQuery({
    queryKey: ['menu'],
    queryFn: dashboardApi.menu,
    staleTime: 30_000,
  })

  const openTab = useWorkspaceStore((s) => s.openTab)
  const deactivateTab = useWorkspaceStore((s) => s.deactivateTab)
  const items: MenuItem[] = menuData?.items ?? []

  // 카테고리별 그룹화
  const grouped = items.reduce<Record<string, MenuItem[]>>((acc, item) => {
    const cat = item.category || '기타'
    ;(acc[cat] = acc[cat] || []).push(item)
    return acc
  }, {})

  const handleMenuClick = (item: MenuItem) => {
    openTab({
      key: `view:${item.id}:default`,
      type: 'data-view',
      title: item.name,
      entityId: item.id,
      params: {},
    })
  }

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-full bg-white border-r border-gray-200 z-30',
        'flex flex-col transition-all duration-200',
        open ? 'w-60' : 'w-0 overflow-hidden'
      )}
    >
      {/* 로고 */}
      <div className="px-4 h-14 flex items-center border-b border-gray-100 shrink-0">
        <span className="font-bold text-gray-900 text-lg">BatchProj</span>
      </div>

      <nav className="flex-1 overflow-y-auto py-4">
        {/* 기본 메뉴 */}
        <ul className="space-y-0.5 px-3 mb-4">
          {NAV_ITEMS.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                end={item.to === '/'}
                onClick={deactivateTab}
                className={({ isActive }) =>
                  cn(
                    'flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-medium',
                    'transition-colors duration-150',
                    isActive
                      ? 'bg-primary-50 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  )
                }
              >
                <span>{item.icon}</span>
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>

        {/* 데이터 뷰 메뉴 */}
        {Object.keys(grouped).length > 0 && (
          <div className="px-3">
            <p className="px-3 mb-1 text-xs font-semibold text-gray-400 uppercase tracking-wider">
              데이터 조회
            </p>
            {Object.entries(grouped).map(([cat, catItems]) => (
              <div key={cat} className="mb-3">
                <p className="px-3 py-1 text-xs text-gray-500">{cat}</p>
                <ul className="space-y-0.5">
                  {catItems.map((item) => (
                    <li key={item.id}>
                      <button
                        onClick={() => handleMenuClick(item)}
                        className="w-full flex items-center gap-2 px-3 py-1.5 rounded-xl text-sm
                                   text-gray-700 hover:bg-gray-50 text-left truncate"
                      >
                        {item.is_favorite && <span className="text-yellow-400 shrink-0">★</span>}
                        <span className="truncate">{item.name}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}
      </nav>
    </aside>
  )
}
