/**
 * 워크스페이스 탭 상태 관리 (Zustand).
 * 열려 있는 탭 목록, 활성 탭, 탭별 데이터를 관리한다.
 *
 * 탭 키 규칙:
 *   - 데이터 뷰: view:{viewId}:{paramHash}
 *   - 배치 작업: batch:{batchJobId}
 */
import { create } from 'zustand'

export type TabType = 'data-view' | 'batch-job'

export interface GridData {
  columns: string[]
  rows: Record<string, unknown>[]
  rowCount: number
  durationMs: number
  runId: string
  loadedAt: string
}

export interface Tab {
  key: string
  type: TabType
  title: string
  entityId: string
  params?: Record<string, unknown>
  gridData?: GridData
  isLoading?: boolean
  error?: string
}

interface WorkspaceState {
  tabs: Tab[]
  activeTabKey: string | null
  openTab: (tab: Tab) => void
  closeTab: (key: string) => void
  setActiveTab: (key: string) => void
  deactivateTab: () => void  // 탭을 닫지 않고 비활성화만 (페이지 콘텐츠 표시)
  updateTab: (key: string, updates: Partial<Tab>) => void
  setGridData: (key: string, data: GridData) => void
  setLoading: (key: string, loading: boolean) => void
  setError: (key: string, error: string | undefined) => void
}

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  tabs: [],
  activeTabKey: null,

  openTab: (tab) =>
    set((state) => {
      // 이미 열려 있으면 해당 탭으로 활성화만
      const existing = state.tabs.find((t) => t.key === tab.key)
      if (existing) {
        return { activeTabKey: tab.key }
      }
      return { tabs: [...state.tabs, tab], activeTabKey: tab.key }
    }),

  closeTab: (key) =>
    set((state) => {
      const idx = state.tabs.findIndex((t) => t.key === key)
      const newTabs = state.tabs.filter((t) => t.key !== key)
      let newActive = state.activeTabKey
      if (state.activeTabKey === key) {
        // 다음 탭 또는 이전 탭으로 이동
        const next = newTabs[idx] ?? newTabs[idx - 1]
        newActive = next?.key ?? null
      }
      return { tabs: newTabs, activeTabKey: newActive }
    }),

  setActiveTab: (key) => set({ activeTabKey: key }),
  deactivateTab: () => set({ activeTabKey: null }),

  updateTab: (key, updates) =>
    set((state) => ({
      tabs: state.tabs.map((t) => (t.key === key ? { ...t, ...updates } : t)),
    })),

  setGridData: (key, data) =>
    set((state) => ({
      tabs: state.tabs.map((t) =>
        t.key === key ? { ...t, gridData: data, isLoading: false, error: undefined } : t
      ),
    })),

  setLoading: (key, loading) =>
    set((state) => ({
      tabs: state.tabs.map((t) => (t.key === key ? { ...t, isLoading: loading } : t)),
    })),

  setError: (key, error) =>
    set((state) => ({
      tabs: state.tabs.map((t) =>
        t.key === key ? { ...t, error, isLoading: false } : t
      ),
    })),
}))
