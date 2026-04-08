import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { dataViewsApi, connectionsApi } from '@/lib/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Button } from '@/components/ui/Button'
import { Card, CardBody } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { EmptyState } from '@/components/ui/EmptyState'
import { Modal } from '@/components/ui/Modal'
import { Input } from '@/components/ui/Input'
import { useWorkspaceStore } from '@/app/store/workspace'

// ── 파라미터 편집기 ────────────────────────────────────────
interface ParamRow {
  param_name: string
  label: string
  param_type: string
  is_required: boolean
  default_value: string
}

function ParamEditor({ params, onChange }: { params: ParamRow[]; onChange: (r: ParamRow[]) => void }) {
  const add = () =>
    onChange([...params, { param_name: '', label: '', param_type: 'STRING', is_required: false, default_value: '' }])
  const remove = (i: number) => onChange(params.filter((_, idx) => idx !== i))
  const setField = (i: number, field: keyof ParamRow, value: string | boolean) =>
    onChange(params.map((p, idx) => (idx === i ? { ...p, [field]: value } : p)))

  return (
    <div>
      <div className="flex items-center justify-between mb-1">
        <span className="text-sm font-medium text-gray-700">파라미터 정의</span>
        <button type="button" onClick={add} className="text-xs text-blue-600 hover:underline">+ 추가</button>
      </div>
      {params.length === 0 && (
        <p className="text-xs text-gray-400">파라미터 없음 (SQL에 :param 없으면 생략)</p>
      )}
      {params.map((p, i) => (
        <div key={i} className="flex gap-2 mb-2 items-start">
          <input className="border border-gray-300 rounded-lg px-2 py-1 text-xs w-28 focus:outline-none focus:ring-1 focus:ring-blue-500"
            placeholder="param_name" value={p.param_name} onChange={(e) => setField(i, 'param_name', e.target.value)} />
          <input className="border border-gray-300 rounded-lg px-2 py-1 text-xs w-28 focus:outline-none focus:ring-1 focus:ring-blue-500"
            placeholder="레이블" value={p.label} onChange={(e) => setField(i, 'label', e.target.value)} />
          <select className="border border-gray-300 rounded-lg px-2 py-1 text-xs focus:outline-none"
            value={p.param_type} onChange={(e) => setField(i, 'param_type', e.target.value)}>
            <option value="STRING">STRING</option>
            <option value="NUMBER">NUMBER</option>
            <option value="BOOLEAN">BOOLEAN</option>
            <option value="DATE">DATE</option>
          </select>
          <input className="border border-gray-300 rounded-lg px-2 py-1 text-xs w-24 focus:outline-none focus:ring-1 focus:ring-blue-500"
            placeholder="기본값" value={p.default_value} onChange={(e) => setField(i, 'default_value', e.target.value)} />
          <button type="button" onClick={() => remove(i)} className="text-gray-400 hover:text-red-500 text-xs mt-1">✕</button>
        </div>
      ))}
    </div>
  )
}

// ── 데이터 뷰 폼 모달 (생성 / 수정 공용) ──────────────────
function DataViewFormModal({ open, onClose, editView }: { open: boolean; onClose: () => void; editView?: any }) {
  const qc = useQueryClient()
  const isEdit = !!editView

  const fromView = (v?: any) => ({
    name: v?.name ?? '',
    connectionId: v?.connection_profile_id ?? '',
    sqlText: v?.sql_text ?? '',
    rowLimit: String(v?.default_row_limit ?? 1000),
    params: (v?.params ?? []).map((p: any) => ({
      param_name: p.param_name,
      label: p.label,
      param_type: p.param_type,
      is_required: p.is_required,
      default_value: p.default_value ?? '',
    })) as ParamRow[],
  })

  const [state, setState] = useState(() => fromView(editView))
  const [errors, setErrors] = useState<Record<string, string>>({})

  // editView 바뀔 때 폼 초기화
  const [lastId, setLastId] = useState(editView?.id)
  if (editView?.id !== lastId) {
    setLastId(editView?.id)
    setState(fromView(editView))
    setErrors({})
  }

  const { data: connections = [] } = useQuery({
    queryKey: ['connections'],
    queryFn: connectionsApi.list,
    enabled: open,
  })

  const mutation = useMutation({
    mutationFn: (data: unknown) =>
      isEdit ? dataViewsApi.update(editView.id, data) : dataViewsApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['data-views'] })
      qc.invalidateQueries({ queryKey: ['menu'] })
      onClose()
    },
  })

  const validate = () => {
    const errs: Record<string, string> = {}
    if (!state.name.trim()) errs.name = '이름은 필수입니다'
    if (!state.connectionId) errs.connectionId = '커넥션을 선택하세요'
    if (!state.sqlText.trim()) errs.sqlText = 'SQL은 필수입니다'
    for (const p of state.params) {
      if (!p.param_name.trim() || !p.label.trim()) { errs.params = '파라미터 이름과 레이블을 입력하세요'; break }
    }
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleSubmit = () => {
    if (!validate()) return
    mutation.mutate({
      name: state.name.trim(),
      connection_profile_id: state.connectionId,
      sql_text: state.sqlText.trim(),
      default_row_limit: parseInt(state.rowLimit) || 1000,
      params: state.params.map((p, i) => ({
        param_name: p.param_name.trim(),
        label: p.label.trim(),
        param_type: p.param_type,
        is_required: p.is_required,
        default_value: p.default_value.trim() || null,
        display_order: i,
      })),
    })
  }

  const labelClass = 'block text-sm font-medium text-gray-700 mb-1'
  const selectClass = 'block w-full rounded-xl border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500'
  const textareaClass = 'block w-full rounded-xl border border-gray-300 px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary-500'

  return (
    <Modal open={open} onClose={onClose} title={isEdit ? '데이터 뷰 수정' : '새 데이터 뷰 생성'} className="max-w-2xl">
      <div className="space-y-4">
        <Input id="dv-name" label="뷰 이름" placeholder="예: 직원 목록 조회"
          value={state.name} onChange={(e) => setState((s) => ({ ...s, name: e.target.value }))} error={errors.name} />

        <div>
          <label className={labelClass}>커넥션</label>
          <select className={selectClass} value={state.connectionId}
            onChange={(e) => setState((s) => ({ ...s, connectionId: e.target.value }))}>
            <option value="">-- 선택 --</option>
            {connections.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          {errors.connectionId && <p className="text-xs text-red-500 mt-1">{errors.connectionId}</p>}
        </div>

        <div>
          <label className={labelClass}>SQL (SELECT)</label>
          <textarea className={textareaClass} rows={5}
            placeholder={"SELECT col1, col2\nFROM table\nWHERE status = :status"}
            value={state.sqlText} onChange={(e) => setState((s) => ({ ...s, sqlText: e.target.value }))} />
          {errors.sqlText && <p className="text-xs text-red-500 mt-1">{errors.sqlText}</p>}
        </div>

        <Input id="dv-row-limit" label="기본 최대 행 수" type="number"
          value={state.rowLimit} onChange={(e) => setState((s) => ({ ...s, rowLimit: e.target.value }))} />

        <ParamEditor
          params={state.params}
          onChange={(params) => setState((s) => ({ ...s, params }))}
        />
        {errors.params && <p className="text-xs text-red-500">{errors.params}</p>}

        {mutation.isError && (
          <p className="text-sm text-red-500">
            {(mutation.error as any)?.response?.data?.detail ?? '처리 실패'}
          </p>
        )}

        <div className="flex justify-end gap-2 pt-2">
          <Button variant="secondary" onClick={onClose} disabled={mutation.isPending}>취소</Button>
          <Button variant="primary" onClick={handleSubmit} loading={mutation.isPending}>
            {isEdit ? '저장' : '생성'}
          </Button>
        </div>
      </div>
    </Modal>
  )
}

// ── 삭제 확인 모달 ─────────────────────────────────────────
function DeleteConfirmModal({
  open, onClose, onConfirm, name, isPending,
}: { open: boolean; onClose: () => void; onConfirm: () => void; name: string; isPending: boolean }) {
  return (
    <Modal open={open} onClose={onClose} title="데이터 뷰 삭제">
      <p className="text-sm text-gray-600 mb-4">
        <span className="font-semibold text-gray-900">"{name}"</span>을(를) 삭제하시겠습니까?<br />
        삭제된 뷰는 복구할 수 없습니다.
      </p>
      <div className="flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose} disabled={isPending}>취소</Button>
        <Button variant="danger" onClick={onConfirm} loading={isPending}>삭제</Button>
      </div>
    </Modal>
  )
}

// ── 메인 페이지 ────────────────────────────────────────────
export function DataCatalogPage() {
  const qc = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const [editView, setEditView] = useState<any>(null)
  const [deleteView, setDeleteView] = useState<any>(null)

  const { data: views = [], isLoading } = useQuery({
    queryKey: ['data-views'],
    queryFn: dataViewsApi.list,
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => dataViewsApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['data-views'] })
      qc.invalidateQueries({ queryKey: ['menu'] })
      setDeleteView(null)
    },
  })

  const openTab = useWorkspaceStore((s) => s.openTab)

  const handleOpen = (view: any) => {
    openTab({
      key: `view:${view.id}:default`,
      type: 'data-view',
      title: view.name,
      entityId: view.id,
      params: {},
    })
  }

  if (isLoading) return <div className="py-20 text-center text-gray-500">로딩 중...</div>

  return (
    <div>
      <PageHeader
        title="데이터 뷰 목록"
        description="등록된 데이터 조회 정의 목록입니다."
        actions={<Button size="sm" onClick={() => setShowCreate(true)}>+ 새 데이터 뷰</Button>}
      />

      <DataViewFormModal open={showCreate} onClose={() => setShowCreate(false)} />
      <DataViewFormModal open={!!editView} onClose={() => setEditView(null)} editView={editView} />
      <DeleteConfirmModal
        open={!!deleteView}
        onClose={() => setDeleteView(null)}
        onConfirm={() => deleteMutation.mutate(deleteView.id)}
        name={deleteView?.name ?? ''}
        isPending={deleteMutation.isPending}
      />

      {views.length === 0 ? (
        <EmptyState title="데이터 뷰 없음" description="새 데이터 뷰를 추가해 주세요." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {views.map((view: any) => (
            <Card key={view.id} className="hover:shadow-md transition-shadow">
              <CardBody>
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-gray-900 truncate">{view.name}</p>
                    {view.category && <Badge variant="neutral" className="mt-1">{view.category}</Badge>}
                    {view.description && (
                      <p className="text-xs text-gray-500 mt-1 line-clamp-2">{view.description}</p>
                    )}
                    <p className="text-xs text-gray-400 mt-1">최대 {view.default_row_limit}행</p>
                    {view.params?.length > 0 && (
                      <p className="text-xs text-gray-400">파라미터 {view.params.length}개</p>
                    )}
                  </div>
                  <div className="flex flex-col items-end gap-1">
                    <Badge variant={view.is_active ? 'success' : 'neutral'}>
                      {view.is_active ? '활성' : '비활성'}
                    </Badge>
                    <button
                      onClick={() => setDeleteView(view)}
                      className="text-gray-300 hover:text-red-500 text-xs"
                      title="삭제"
                    >
                      🗑
                    </button>
                  </div>
                </div>
                <div className="mt-3 flex gap-2">
                  <Button size="sm" onClick={() => handleOpen(view)}>열기</Button>
                  <Button size="sm" variant="secondary" onClick={() => setEditView(view)}>수정</Button>
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
