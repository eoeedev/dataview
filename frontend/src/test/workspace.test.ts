/**
 * workspace store 단위 테스트
 */
import { describe, it, expect, beforeEach } from 'vitest'
import { useWorkspaceStore } from '@/app/store/workspace'

describe('useWorkspaceStore', () => {
  beforeEach(() => {
    // 각 테스트 전에 스토어를 초기 상태로 리셋
    useWorkspaceStore.setState({ tabs: [], activeTabKey: null })
  })

  it('탭을 열 수 있다', () => {
    const { openTab } = useWorkspaceStore.getState()
    openTab({
      key: 'view:abc:default',
      type: 'data-view',
      title: '테스트 뷰',
      entityId: 'abc',
    })

    const { tabs, activeTabKey } = useWorkspaceStore.getState()
    expect(tabs).toHaveLength(1)
    expect(tabs[0].key).toBe('view:abc:default')
    expect(activeTabKey).toBe('view:abc:default')
  })

  it('같은 키의 탭은 중복으로 열리지 않는다', () => {
    const { openTab } = useWorkspaceStore.getState()
    openTab({ key: 'view:abc:default', type: 'data-view', title: 'A', entityId: 'abc' })
    openTab({ key: 'view:abc:default', type: 'data-view', title: 'A', entityId: 'abc' })

    expect(useWorkspaceStore.getState().tabs).toHaveLength(1)
  })

  it('탭을 닫으면 목록에서 제거된다', () => {
    const { openTab, closeTab } = useWorkspaceStore.getState()
    openTab({ key: 'view:abc:default', type: 'data-view', title: 'A', entityId: 'abc' })
    openTab({ key: 'view:xyz:default', type: 'data-view', title: 'B', entityId: 'xyz' })

    closeTab('view:abc:default')
    const { tabs } = useWorkspaceStore.getState()
    expect(tabs).toHaveLength(1)
    expect(tabs[0].key).toBe('view:xyz:default')
  })

  it('그리드 데이터를 탭에 저장할 수 있다', () => {
    const { openTab, setGridData } = useWorkspaceStore.getState()
    openTab({ key: 'view:abc:default', type: 'data-view', title: 'A', entityId: 'abc' })

    const gridData = {
      columns: ['id', 'name'],
      rows: [{ id: 1, name: '홍길동' }],
      rowCount: 1,
      durationMs: 120,
      runId: 'run-1',
      loadedAt: new Date().toISOString(),
    }
    setGridData('view:abc:default', gridData)

    const tab = useWorkspaceStore.getState().tabs[0]
    expect(tab.gridData?.rowCount).toBe(1)
    expect(tab.gridData?.columns).toEqual(['id', 'name'])
    expect(tab.isLoading).toBe(false)
  })

  it('탭에 에러 상태를 설정할 수 있다', () => {
    const { openTab, setError } = useWorkspaceStore.getState()
    openTab({ key: 'view:abc:default', type: 'data-view', title: 'A', entityId: 'abc' })

    setError('view:abc:default', '연결 실패')

    const tab = useWorkspaceStore.getState().tabs[0]
    expect(tab.error).toBe('연결 실패')
    expect(tab.isLoading).toBe(false)
  })
})
