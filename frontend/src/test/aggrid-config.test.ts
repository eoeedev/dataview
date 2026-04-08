/**
 * AG Grid Enterprise 설정 단위 테스트.
 * 실제 렌더링 없이 설정값과 상태 저장 로직을 검증한다.
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { saveGridState, loadGridState, clearGridState } from '@/lib/storage'

describe('그리드 상태 저장/복원', () => {
  const KEY = 'test-tab-key'

  afterEach(() => {
    clearGridState(KEY)
  })

  it('그리드 상태를 저장하고 복원할 수 있다', () => {
    const state = {
      columnState: [{ colId: 'id', width: 100, hide: false }],
      filterModel: { name: { filterType: 'text', type: 'contains', filter: 'test' } },
      advancedFilter: null,
      pivotMode: false,
    }

    saveGridState(KEY, state)
    const loaded = loadGridState(KEY)

    expect(loaded).toEqual(state)
  })

  it('저장되지 않은 키는 null을 반환한다', () => {
    expect(loadGridState('nonexistent-key')).toBeNull()
  })

  it('필터 모드(column/advanced) 상태를 분리해 저장할 수 있다', () => {
    const columnState = {
      columnState: [],
      filterModel: { col1: { filterType: 'set', values: ['A', 'B'] } },
      advancedFilter: null,
      pivotMode: false,
    }

    const advancedState = {
      columnState: [],
      filterModel: null,
      advancedFilter: {
        filterType: 'join',
        type: 'AND',
        conditions: [],
      },
      pivotMode: false,
    }

    // 각 모드의 상태를 별도 키로 저장
    saveGridState(KEY + '_column', columnState)
    saveGridState(KEY + '_advanced', advancedState)

    const loadedColumn = loadGridState(KEY + '_column') as any
    const loadedAdvanced = loadGridState(KEY + '_advanced') as any

    expect(loadedColumn.filterModel?.col1?.filterType).toBe('set')
    expect(loadedAdvanced.advancedFilter?.filterType).toBe('join')

    clearGridState(KEY + '_column')
    clearGridState(KEY + '_advanced')
  })

  it('피벗 모드 상태가 포함된 상태를 저장할 수 있다', () => {
    const pivotState = {
      columnState: [
        { colId: 'dept', rowGroup: true, pivot: false },
        { colId: 'salary', aggFunc: 'sum', pivot: false },
        { colId: 'quarter', rowGroup: false, pivot: true },
      ],
      filterModel: {},
      advancedFilter: null,
      pivotMode: true,
    }

    saveGridState(KEY, pivotState)
    const loaded = loadGridState(KEY) as any

    expect(loaded.pivotMode).toBe(true)
    expect(loaded.columnState.find((c: any) => c.colId === 'dept').rowGroup).toBe(true)
  })
})

describe('AG Grid 기본 설정 검증', () => {
  it('defaultGridOptions에 Enterprise 기능이 포함된다', async () => {
    const { defaultGridOptions } = await import('@/lib/aggrid')
    expect(defaultGridOptions.sideBar).toBeDefined()
    expect(defaultGridOptions.enableRangeSelection).toBe(true)
    expect(defaultGridOptions.rowGroupPanelShow).toBe('always')
    expect(defaultGridOptions.pivotPanelShow).toBe('always')
  })

  it('sideBar에 columns와 filters 패널이 포함된다', async () => {
    const { defaultGridOptions } = await import('@/lib/aggrid')
    const panels = (defaultGridOptions.sideBar as any).toolPanels.map((p: any) => p.id)
    expect(panels).toContain('columns')
    expect(panels).toContain('filters')
  })
})
