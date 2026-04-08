/**
 * 데이터 뷰 탭 컴포넌트.
 * 뷰 상세(SQL, 파라미터) 조회 → 파라미터 입력 → 데이터 로드 → AG Grid Enterprise로 표시.
 */
import { useCallback, useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { AgGridReact } from 'ag-grid-react'
import type { ColDef, GridApi, GridReadyEvent, GridState } from 'ag-grid-enterprise'
import { Button } from '@/components/ui/Button'
import { useWorkspaceStore, type Tab } from '@/app/store/workspace'
import { dataViewsApi, connectionsApi } from '@/lib/api'
import { defaultGridOptions } from '@/lib/aggrid'
import { loadGridState, saveGridState } from '@/lib/storage'
import { ErrorState } from '@/components/ui/ErrorState'

type FilterMode = 'column' | 'advanced'

interface DataViewTabProps {
  tab: Tab
}

export function DataViewTab({ tab }: DataViewTabProps) {
  const { setGridData, setLoading, setError } = useWorkspaceStore()
  const gridApiRef = useRef<GridApi | null>(null)
  const initDoneRef = useRef(false)

  const [filterMode, setFilterMode] = useState<FilterMode>('column')
  const [pivotMode, setPivotMode] = useState(false)
  const [showSql, setShowSql] = useState(false)
  // 파라미터 로컬 상태 — 뷰 상세 로드 후 default_value로 초기화됨
  const [paramValues, setParamValues] = useState<Record<string, string>>({})
  const [paramsReady, setParamsReady] = useState(false)

  // 뷰 상세 조회 (SQL, 파라미터 정의, 커넥션 정보)
  const { data: viewDetail } = useQuery({
    queryKey: ['data-views', tab.entityId],
    queryFn: () => dataViewsApi.get(tab.entityId),
    staleTime: 60_000,
  })

  // 커넥션 이름 조회
  const { data: connections = [] } = useQuery({
    queryKey: ['connections'],
    queryFn: connectionsApi.list,
    staleTime: 60_000,
  })
  const connName = viewDetail
    ? (connections.find((c: any) => c.id === viewDetail.connection_profile_id) as any)?.name ?? viewDetail.connection_profile_id
    : ''

  // 뷰 상세가 로드되면 파라미터 default_value로 초기화 (최초 1회)
  useEffect(() => {
    if (!viewDetail || paramsReady) return
    const defaults: Record<string, string> = {}
    for (const p of viewDetail.params ?? []) {
      defaults[p.param_name] = p.default_value ?? ''
    }
    setParamValues(defaults)
    setParamsReady(true)
  }, [viewDetail, paramsReady])

  // 컬럼 자동 생성
  const colDefs: ColDef[] = (tab.gridData?.columns ?? []).map((col) => ({
    field: col,
    headerName: col,
    filter: true,
    sortable: true,
    resizable: true,
    enableRowGroup: true,
    enablePivot: true,
    enableValue: true,
  }))

  const handleLoad = useCallback(async () => {
    setLoading(tab.key, true)
    // 빈 문자열 파라미터는 제외 (backend default_value로 채워짐)
    const filteredParams: Record<string, unknown> = {}
    for (const [k, v] of Object.entries(paramValues)) {
      if (v !== '') filteredParams[k] = v
    }
    try {
      const result = await dataViewsApi.load(tab.entityId, { params: filteredParams })
      setGridData(tab.key, {
        columns: result.columns,
        rows: result.rows,
        rowCount: result.row_count,
        durationMs: result.duration_ms,
        runId: result.run_id,
        loadedAt: new Date().toISOString(),
      })
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : '데이터 로드 실패'
      setError(tab.key, msg)
    }
  }, [tab.key, tab.entityId, paramValues, setGridData, setLoading, setError])

  // 파라미터 초기화 완료 후 최초 1회 자동 로드
  useEffect(() => {
    if (paramsReady && !tab.gridData && !tab.isLoading && !tab.error) {
      handleLoad()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [paramsReady])

  const onGridReady = useCallback(
    (params: GridReadyEvent) => {
      if (initDoneRef.current) return
      initDoneRef.current = true
      gridApiRef.current = params.api

      const saved = loadGridState(tab.key) as GridState | null
      if (saved) {
        try {
          params.api.applyColumnState({ state: (saved as any).columnState, applyOrder: true })
          if ((saved as any).filterModel) params.api.setFilterModel((saved as any).filterModel)
        } catch {
          // 상태 복원 실패 무시
        }
      }
    },
    [tab.key]
  )

  const saveState = useCallback(() => {
    const api = gridApiRef.current
    if (!api) return
    saveGridState(tab.key, {
      columnState: api.getColumnState(),
      filterModel: filterMode === 'column' ? api.getFilterModel() : null,
      advancedFilter: filterMode === 'advanced' ? api.getAdvancedFilterModel() : null,
      pivotMode,
    })
  }, [tab.key, filterMode, pivotMode])

  const handleFilterModeChange = (mode: FilterMode) => {
    const api = gridApiRef.current
    if (!api) return
    setFilterMode(mode)
    api.setGridOption('enableAdvancedFilter', mode === 'advanced')
    if (mode === 'advanced') {
      api.setFilterModel(null)
    } else {
      api.setAdvancedFilterModel(null)
    }
  }

  const handlePivotToggle = () => {
    const api = gridApiRef.current
    if (!api) return
    const next = !pivotMode
    setPivotMode(next)
    api.setGridOption('pivotMode', next)
    saveState()
  }

  if (tab.error) {
    return <ErrorState message={tab.error} onRetry={handleLoad} />
  }

  const hasParams = (viewDetail?.params ?? []).length > 0

  return (
    <div className="flex flex-col h-full">
      {/* SQL / 파라미터 정보 패널 */}
      {viewDetail && (
        <div className="border-b border-gray-200 bg-white">
          {/* SQL 토글 헤더 */}
          <button
            className="w-full flex items-center gap-2 px-4 py-2 text-left hover:bg-gray-50 text-sm"
            onClick={() => setShowSql((v) => !v)}
          >
            <span className="text-gray-400 select-none">{showSql ? '▼' : '▶'}</span>
            <span className="font-medium text-gray-700">SELECT SQL</span>
            <span className="text-xs text-gray-400 ml-1">— {viewDetail.name}</span>
            <span className="ml-auto text-xs text-gray-400">
              커넥션: {connName}
            </span>
          </button>

          {showSql && (
            <div className="px-4 pb-3">
              <pre className="bg-gray-900 text-green-400 rounded-lg p-3 text-xs overflow-x-auto font-mono whitespace-pre-wrap">
                {viewDetail.sql_text}
              </pre>
            </div>
          )}

          {/* 파라미터 입력 영역 */}
          {hasParams && (
            <div className="px-4 pb-3 flex flex-wrap gap-3">
              {viewDetail.params.map((p: any) => (
                <div key={p.param_name} className="flex flex-col gap-0.5 min-w-[140px]">
                  <label className="text-xs font-medium text-gray-600">
                    {p.label ?? p.param_name}
                    {!p.is_required && (
                      <span className="ml-1 text-gray-400 font-normal">(선택)</span>
                    )}
                  </label>
                  <input
                    type="text"
                    className="border border-gray-300 rounded px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                    placeholder={p.default_value ?? ''}
                    value={paramValues[p.param_name] ?? ''}
                    onChange={(e) =>
                      setParamValues((prev) => ({ ...prev, [p.param_name]: e.target.value }))
                    }
                  />
                  {p.default_value && (
                    <span className="text-xs text-gray-400">기본값: {p.default_value}</span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 툴바 */}
      <div className="flex items-center gap-2 px-4 py-2 border-b border-gray-100 bg-gray-50 flex-wrap">
        <Button
          size="sm"
          onClick={handleLoad}
          loading={tab.isLoading}
          disabled={tab.isLoading}
        >
          데이터 로드
        </Button>

        <div className="flex items-center gap-1 ml-2">
          <span className="text-xs text-gray-500">필터:</span>
          <button
            onClick={() => handleFilterModeChange('column')}
            className={`px-2 py-1 text-xs rounded-lg ${filterMode === 'column' ? 'bg-primary-600 text-white' : 'bg-white border text-gray-600'}`}
          >
            기본
          </button>
          <button
            onClick={() => handleFilterModeChange('advanced')}
            className={`px-2 py-1 text-xs rounded-lg ${filterMode === 'advanced' ? 'bg-primary-600 text-white' : 'bg-white border text-gray-600'}`}
          >
            고급
          </button>
        </div>

        <button
          onClick={handlePivotToggle}
          className={`ml-2 px-2 py-1 text-xs rounded-lg ${pivotMode ? 'bg-purple-600 text-white' : 'bg-white border text-gray-600'}`}
        >
          피벗 분석
        </button>

        {tab.gridData && (
          <span className="ml-auto text-xs text-gray-400">
            {tab.gridData.rowCount}행 · {tab.gridData.durationMs}ms
            {tab.gridData.loadedAt && (
              <span className="ml-2">({new Date(tab.gridData.loadedAt).toLocaleTimeString()})</span>
            )}
          </span>
        )}
      </div>

      {/* AG Grid — flex-1 + minHeight:0 으로 부모 flex 컨테이너에서 남은 공간 전부 차지 */}
      <div className="ag-theme-alpine flex-1" style={{ minHeight: 0 }}>
        <AgGridReact
          {...defaultGridOptions}
          columnDefs={colDefs}
          rowData={tab.gridData?.rows ?? []}
          enableAdvancedFilter={filterMode === 'advanced'}
          pivotMode={pivotMode}
          onGridReady={onGridReady}
          onColumnMoved={saveState}
          onColumnResized={saveState}
          onSortChanged={saveState}
          onFilterChanged={saveState}
          onColumnPivotModeChanged={saveState}
        />
      </div>
    </div>
  )
}
