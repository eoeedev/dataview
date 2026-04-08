import { useQuery } from '@tanstack/react-query'
import { logsApi } from '@/lib/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Card, CardBody } from '@/components/ui/Card'

export function LogsPage() {
  const { data: logs = [], isLoading } = useQuery({
    queryKey: ['logs'],
    queryFn: () => logsApi.getLogs(100),
    refetchInterval: 15_000,
  })

  if (isLoading) return <div className="py-20 text-center text-gray-500">로딩 중...</div>

  return (
    <div>
      <PageHeader title="실행 로그" description="최근 감사 이벤트 및 실행 이력을 확인합니다." />
      <Card>
        <CardBody className="p-0">
          {logs.length === 0 ? (
            <p className="text-sm text-gray-400 p-6 text-center">로그 없음</p>
          ) : (
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500">
                <tr>
                  <th className="px-4 py-2 text-left font-medium">엔티티</th>
                  <th className="px-4 py-2 text-left font-medium">액션</th>
                  <th className="px-4 py-2 text-left font-medium">actor</th>
                  <th className="px-4 py-2 text-left font-medium">시각</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {logs.map((log: any) => (
                  <tr key={log.id} className="hover:bg-gray-50">
                    <td className="px-4 py-2 text-gray-700">
                      {log.entity_type}:{log.entity_id?.slice(0, 8)}
                    </td>
                    <td className="px-4 py-2 font-medium">{log.action}</td>
                    <td className="px-4 py-2 text-gray-500">{log.actor ?? '-'}</td>
                    <td className="px-4 py-2 text-gray-400 text-xs">{log.created_at}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardBody>
      </Card>
    </div>
  )
}
