import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { batchJobsApi, connectionsApi } from '@/lib/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Button } from '@/components/ui/Button'
import { Card, CardBody } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { EmptyState } from '@/components/ui/EmptyState'
import { Modal } from '@/components/ui/Modal'
import { Input } from '@/components/ui/Input'

// ── SQL 토글 블록 ──────────────────────────────────────────
function SqlBlock({ label, sql }: { label: string; sql: string }) {
  const [open, setOpen] = useState(false)
  return (
    <div className="mt-2">
      <button
        className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-800"
        onClick={() => setOpen((v) => !v)}
      >
        <span>{open ? '▼' : '▶'}</span>
        <span className="font-medium">{label}</span>
      </button>
      {open && (
        <pre className="mt-1 bg-gray-900 text-green-400 rounded-lg p-2 text-xs overflow-x-auto font-mono whitespace-pre-wrap">
          {sql}
        </pre>
      )}
    </div>
  )
}

// ── 배치 작업 폼 모달 (생성 / 수정 공용) ─────────────────
interface FormData {
  name: string
  source_connection_profile_id: string
  target_connection_profile_id: string
  source_sql: string
  target_sql: string
  fetch_size: string
  chunk_size: string
  cron_expression: string
  timezone: string
}

function toForm(job?: any): FormData {
  return {
    name: job?.name ?? '',
    source_connection_profile_id: job?.source_connection_profile_id ?? '',
    target_connection_profile_id: job?.target_connection_profile_id ?? '',
    source_sql: job?.source_sql ?? '',
    target_sql: job?.target_sql ?? '',
    fetch_size: String(job?.fetch_size ?? 1000),
    chunk_size: String(job?.chunk_size ?? 200),
    cron_expression: job?.cron_expression ?? '',
    timezone: job?.timezone ?? 'Asia/Seoul',
  }
}

function BatchJobFormModal({
  open,
  onClose,
  editJob,
}: {
  open: boolean
  onClose: () => void
  editJob?: any  // undefined → 생성 모드, object → 수정 모드
}) {
  const qc = useQueryClient()
  const isEdit = !!editJob
  const [form, setForm] = useState<FormData>(() => toForm(editJob))
  const [errors, setErrors] = useState<Partial<FormData>>({})

  // editJob 바뀔 때(모달 열릴 때) 폼 초기화
  const [lastJobId, setLastJobId] = useState<string | undefined>(editJob?.id)
  if (editJob?.id !== lastJobId) {
    setLastJobId(editJob?.id)
    setForm(toForm(editJob))
    setErrors({})
  }

  const { data: connections = [] } = useQuery({
    queryKey: ['connections'],
    queryFn: connectionsApi.list,
    enabled: open,
  })

  const mutation = useMutation({
    mutationFn: (data: unknown) =>
      isEdit ? batchJobsApi.update(editJob.id, data) : batchJobsApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['batch-jobs'] })
      onClose()
    },
  })

  const set = (field: keyof FormData) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
      setForm((prev) => ({ ...prev, [field]: e.target.value }))

  const validate = () => {
    const errs: Partial<FormData> = {}
    if (!form.name.trim()) errs.name = '이름은 필수입니다'
    if (!form.source_connection_profile_id) errs.source_connection_profile_id = '소스 커넥션을 선택하세요'
    if (!form.target_connection_profile_id) errs.target_connection_profile_id = '타겟 커넥션을 선택하세요'
    if (!form.source_sql.trim()) errs.source_sql = 'Source SQL은 필수입니다'
    if (!form.target_sql.trim()) errs.target_sql = 'Target SQL은 필수입니다'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleSubmit = () => {
    if (!validate()) return
    mutation.mutate({
      name: form.name.trim(),
      source_connection_profile_id: form.source_connection_profile_id,
      target_connection_profile_id: form.target_connection_profile_id,
      source_sql: form.source_sql.trim(),
      target_sql: form.target_sql.trim(),
      fetch_size: parseInt(form.fetch_size) || 1000,
      chunk_size: parseInt(form.chunk_size) || 200,
      cron_expression: form.cron_expression.trim() || null,
      timezone: form.timezone.trim() || 'Asia/Seoul',
    })
  }

  const labelClass = 'block text-sm font-medium text-gray-700 mb-1'
  const selectClass = 'block w-full rounded-xl border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500'
  const textareaClass = 'block w-full rounded-xl border border-gray-300 px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary-500'

  return (
    <Modal open={open} onClose={onClose} title={isEdit ? '배치 작업 수정' : '새 배치 작업 생성'} className="max-w-2xl">
      <div className="space-y-4">
        <Input id="name" label="작업 이름" placeholder="예: daily-employee-sync"
          value={form.name} onChange={set('name')} error={errors.name} />

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className={labelClass}>소스 커넥션 (읽기)</label>
            <select className={selectClass} value={form.source_connection_profile_id} onChange={set('source_connection_profile_id')}>
              <option value="">-- 선택 --</option>
              {connections.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            {errors.source_connection_profile_id && <p className="text-xs text-red-500 mt-1">{errors.source_connection_profile_id}</p>}
          </div>
          <div>
            <label className={labelClass}>타겟 커넥션 (쓰기)</label>
            <select className={selectClass} value={form.target_connection_profile_id} onChange={set('target_connection_profile_id')}>
              <option value="">-- 선택 --</option>
              {connections.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            {errors.target_connection_profile_id && <p className="text-xs text-red-500 mt-1">{errors.target_connection_profile_id}</p>}
          </div>
        </div>

        <div>
          <label className={labelClass}>Source SQL (SELECT)</label>
          <textarea className={textareaClass} rows={4}
            placeholder="SELECT col1, col2 FROM source_table"
            value={form.source_sql} onChange={set('source_sql')} />
          {errors.source_sql && <p className="text-xs text-red-500 mt-1">{errors.source_sql}</p>}
        </div>

        <div>
          <label className={labelClass}>Target SQL (INSERT / MERGE)</label>
          <textarea className={textareaClass} rows={5}
            placeholder={"INSERT INTO target_table(col1, col2)\nVALUES (:col1, :col2)\nON CONFLICT (col1) DO UPDATE SET col2 = EXCLUDED.col2"}
            value={form.target_sql} onChange={set('target_sql')} />
          {errors.target_sql && <p className="text-xs text-red-500 mt-1">{errors.target_sql}</p>}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <Input id="fetch_size" label="Fetch Size (행/회)" type="number"
            value={form.fetch_size} onChange={set('fetch_size')} />
          <Input id="chunk_size" label="Chunk Size (행/커밋)" type="number"
            value={form.chunk_size} onChange={set('chunk_size')} />
        </div>

        <details className="border border-gray-200 rounded-xl" open={!!editJob?.cron_expression}>
          <summary className="px-3 py-2 text-sm text-gray-600 cursor-pointer select-none">스케줄 설정 (선택)</summary>
          <div className="px-3 pb-3 pt-2 grid grid-cols-2 gap-3">
            <Input id="cron_expression" label="Cron 표현식" placeholder="예: 0 2 * * *"
              value={form.cron_expression} onChange={set('cron_expression')} />
            <Input id="timezone" label="타임존" placeholder="Asia/Seoul"
              value={form.timezone} onChange={set('timezone')} />
          </div>
        </details>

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
}: {
  open: boolean; onClose: () => void; onConfirm: () => void; name: string; isPending: boolean
}) {
  return (
    <Modal open={open} onClose={onClose} title="배치 작업 삭제">
      <p className="text-sm text-gray-600 mb-4">
        <span className="font-semibold text-gray-900">"{name}"</span>을(를) 삭제하시겠습니까?<br />
        삭제된 작업은 복구할 수 없습니다.
      </p>
      <div className="flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose} disabled={isPending}>취소</Button>
        <Button variant="danger" onClick={onConfirm} loading={isPending}>삭제</Button>
      </div>
    </Modal>
  )
}

// ── 메인 페이지 ────────────────────────────────────────────
export function BatchCatalogPage() {
  const qc = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const [editJob, setEditJob] = useState<any>(null)
  const [deleteJob, setDeleteJob] = useState<any>(null)

  const { data: jobs = [], isLoading } = useQuery({
    queryKey: ['batch-jobs'],
    queryFn: batchJobsApi.list,
  })

  const runMutation = useMutation({
    mutationFn: (id: string) => batchJobsApi.run(id, { params: {} }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['batch-jobs'] }),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => batchJobsApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['batch-jobs'] })
      setDeleteJob(null)
    },
  })

  if (isLoading) return <div className="py-20 text-center text-gray-500">로딩 중...</div>

  return (
    <div>
      <PageHeader
        title="배치 작업 관리"
        description="데이터 이관 배치 작업을 관리합니다."
        actions={<Button size="sm" onClick={() => setShowCreate(true)}>+ 새 배치 작업</Button>}
      />

      {/* 생성 모달 */}
      <BatchJobFormModal open={showCreate} onClose={() => setShowCreate(false)} />

      {/* 수정 모달 */}
      <BatchJobFormModal open={!!editJob} onClose={() => setEditJob(null)} editJob={editJob} />

      {/* 삭제 확인 모달 */}
      <DeleteConfirmModal
        open={!!deleteJob}
        onClose={() => setDeleteJob(null)}
        onConfirm={() => deleteMutation.mutate(deleteJob.id)}
        name={deleteJob?.name ?? ''}
        isPending={deleteMutation.isPending}
      />

      {jobs.length === 0 ? (
        <EmptyState title="배치 작업 없음" description="새 배치 작업을 추가해 주세요." />
      ) : (
        <div className="space-y-3">
          {jobs.map((job: any) => (
            <Card key={job.id}>
              <CardBody>
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-semibold text-gray-900 truncate">{job.name}</span>
                      {job.category && <Badge variant="neutral">{job.category}</Badge>}
                      <Badge variant={job.is_scheduled ? 'info' : 'neutral'}>
                        {job.is_scheduled ? '스케줄 활성' : '스케줄 없음'}
                      </Badge>
                    </div>
                    {job.cron_expression && (
                      <p className="text-xs text-gray-500 mt-0.5">cron: {job.cron_expression} ({job.timezone})</p>
                    )}
                    <p className="text-xs text-gray-400 mt-0.5">
                      fetch: {job.fetch_size}행 · chunk: {job.chunk_size}행
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <Button variant="secondary" size="sm" onClick={() => setEditJob(job)}>수정</Button>
                    <Button
                      variant="primary" size="sm"
                      loading={runMutation.isPending && runMutation.variables === job.id}
                      onClick={() => runMutation.mutate(job.id)}
                    >
                      수동 실행
                    </Button>
                    <button
                      onClick={() => setDeleteJob(job)}
                      className="text-gray-400 hover:text-red-500 text-xs px-1"
                      title="삭제"
                    >
                      🗑
                    </button>
                  </div>
                </div>

                <div className="mt-1">
                  {job.source_sql && <SqlBlock label="Source SQL (SELECT)" sql={job.source_sql} />}
                  {job.target_sql && <SqlBlock label="Target SQL (INSERT/MERGE)" sql={job.target_sql} />}
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
