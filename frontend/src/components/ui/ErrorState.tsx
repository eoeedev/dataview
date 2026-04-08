interface ErrorStateProps {
  message?: string
  onRetry?: () => void
}

export function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="text-4xl mb-4">⚠️</div>
      <h3 className="text-base font-semibold text-gray-900">오류가 발생했습니다</h3>
      {message && <p className="mt-1 text-sm text-red-500">{message}</p>}
      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-4 px-4 py-2 text-sm bg-primary-600 text-white rounded-xl hover:bg-primary-700"
        >
          다시 시도
        </button>
      )}
    </div>
  )
}
