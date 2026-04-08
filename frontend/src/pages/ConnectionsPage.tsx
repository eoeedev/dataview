import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { connectionsApi } from '@/lib/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Button } from '@/components/ui/Button'
import { Card, CardBody } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { EmptyState } from '@/components/ui/EmptyState'

export function ConnectionsPage() {
  const qc = useQueryClient()
  const { data: connections = [], isLoading } = useQuery({
    queryKey: ['connections'],
    queryFn: connectionsApi.list,
  })

  const testMutation = useMutation({
    mutationFn: (id: string) => connectionsApi.test(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['connections'] }),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => connectionsApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['connections'] }),
  })

  if (isLoading) return <div className="py-20 text-center text-gray-500">로딩 중...</div>

  return (
    <div>
      <PageHeader
        title="접속 정보 관리"
        description="외부 DB 접속 정보를 관리합니다."
        actions={<Button size="sm">+ 새 접속 정보</Button>}
      />

      {connections.length === 0 ? (
        <EmptyState title="접속 정보 없음" description="새 접속 정보를 추가해 주세요." />
      ) : (
        <div className="space-y-3">
          {connections.map((conn: any) => (
            <Card key={conn.id}>
              <CardBody className="flex items-center justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-gray-900 truncate">{conn.name}</span>
                    <Badge variant={conn.db_type === 'ORACLE' ? 'warning' : 'info'}>
                      {conn.db_type}
                    </Badge>
                    {conn.last_test_status && (
                      <Badge
                        variant={conn.last_test_status === 'SUCCESS' ? 'success' : 'error'}
                      >
                        {conn.last_test_status}
                      </Badge>
                    )}
                  </div>
                  <p className="text-sm text-gray-500 mt-0.5 truncate">
                    {conn.host}:{conn.port} / {conn.username}
                  </p>
                  {conn.last_test_message && (
                    <p className="text-xs text-gray-400 mt-0.5">{conn.last_test_message}</p>
                  )}
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <Button
                    variant="secondary"
                    size="sm"
                    loading={testMutation.isPending && testMutation.variables === conn.id}
                    onClick={() => testMutation.mutate(conn.id)}
                  >
                    연결 테스트
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => {
                      if (confirm('삭제하시겠습니까?')) deleteMutation.mutate(conn.id)
                    }}
                  >
                    삭제
                  </Button>
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
