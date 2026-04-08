import { useQuery } from '@tanstack/react-query'
import { dashboardApi } from '@/lib/api'
import { Card, CardBody, CardHeader } from '@/components/ui/Card'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { PageHeader } from '@/components/ui/PageHeader'
import { ErrorState } from '@/components/ui/ErrorState'

export function DashboardPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['dashboard'],
    queryFn: dashboardApi.summary,
    refetchInterval: 30_000,
  })

  if (isLoading) {
    return <div className="flex items-center justify-center py-20 text-gray-500">로딩 중...</div>
  }
  if (error) {
    return <ErrorState message="대시보드 데이터를 불러올 수 없습니다." onRetry={refetch} />
  }

  return (
    <div className="space-y-6">
      <PageHeader title="대시보드" description="전체 현황을 한눈에 확인합니다." />

      {/* 요약 카드 */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard label="데이터 뷰" value={data?.total_data_views ?? 0} icon="📊" />
        <StatCard label="배치 작업" value={data?.total_batch_jobs ?? 0} icon="⚙️" />
        <StatCard label="활성 스케줄" value={data?.active_schedules ?? 0} icon="🕐" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 최근 조회 이력 */}
        <Card>
          <CardHeader>
            <h2 className="font-semibold text-gray-800">최근 조회 이력</h2>
          </CardHeader>
          <CardBody className="p-0">
            {data?.recent_view_runs?.length === 0 ? (
              <p className="text-sm text-gray-400 p-4">이력 없음</p>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500">
                  <tr>
                    <th className="px-4 py-2 text-left font-medium">상태</th>
                    <th className="px-4 py-2 text-right font-medium">행 수</th>
                    <th className="px-4 py-2 text-right font-medium">시간(ms)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data?.recent_view_runs?.map((r: any) => (
                    <tr key={r.id}>
                      <td className="px-4 py-2">
                        <Badge variant={statusVariant(r.status)}>{r.status}</Badge>
                      </td>
                      <td className="px-4 py-2 text-right">{r.row_count ?? '-'}</td>
                      <td className="px-4 py-2 text-right">{r.duration_ms ?? '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardBody>
        </Card>

        {/* 최근 배치 실행 */}
        <Card>
          <CardHeader>
            <h2 className="font-semibold text-gray-800">최근 배치 실행</h2>
          </CardHeader>
          <CardBody className="p-0">
            {data?.recent_batch_runs?.length === 0 ? (
              <p className="text-sm text-gray-400 p-4">이력 없음</p>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500">
                  <tr>
                    <th className="px-4 py-2 text-left font-medium">상태</th>
                    <th className="px-4 py-2 text-left font-medium">트리거</th>
                    <th className="px-4 py-2 text-right font-medium">처리 건수</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data?.recent_batch_runs?.map((r: any) => (
                    <tr key={r.id}>
                      <td className="px-4 py-2">
                        <Badge variant={statusVariant(r.status)}>{r.status}</Badge>
                      </td>
                      <td className="px-4 py-2 text-gray-500">{r.trigger_type}</td>
                      <td className="px-4 py-2 text-right">{r.write_count ?? '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardBody>
        </Card>
      </div>

      {/* 최근 실패 */}
      {data?.recent_failures?.length > 0 && (
        <Card>
          <CardHeader>
            <h2 className="font-semibold text-red-600">최근 실패 목록</h2>
          </CardHeader>
          <CardBody className="p-0">
            <table className="w-full text-sm">
              <tbody className="divide-y divide-gray-100">
                {data?.recent_failures?.map((r: any) => (
                  <tr key={r.id}>
                    <td className="px-4 py-2 text-red-500 truncate max-w-xs">
                      {r.error_summary ?? '에러 없음'}
                    </td>
                    <td className="px-4 py-2 text-right text-gray-400 text-xs">
                      {r.queued_at}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardBody>
        </Card>
      )}
    </div>
  )
}

function StatCard({ label, value, icon }: { label: string; value: number; icon: string }) {
  return (
    <Card>
      <CardBody className="flex items-center gap-4">
        <span className="text-3xl">{icon}</span>
        <div>
          <p className="text-sm text-gray-500">{label}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </CardBody>
    </Card>
  )
}
