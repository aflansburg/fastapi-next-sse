"use client"
import { useState, useEffect, useRef } from "react"

export default function Home() {
  const [isLoading, setIsLoading] = useState(false)
  const [progress, setProgress] = useState<{ step: number; total: number; message: string } | null>(null)
  const [status, setStatus] = useState<string>("")
  const [codename, setCodename] = useState<string>("")
  const eventSourceRef = useRef<EventSource | null>(null)

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close()
        eventSourceRef.current = null
      }
    }
  }, [])

  const handleProcessRun = () => {
    // Close any existing connection
    if (eventSourceRef.current) {
      eventSourceRef.current.close()
    }

    setIsLoading(true)
    setProgress(null)
    setStatus("Connecting...")

    const eventSource = new EventSource('/api/process-stream')
    eventSourceRef.current = eventSource

    eventSource.onmessage = (event) => {
      const data = JSON.parse(event.data)
      
      switch (data.type) {
        case 'progress':
          setProgress({ step: data.step, total: data.total, message: data.message })
          setStatus(data.message)
          setCodename(data.codename)
          break
        case 'complete':
          setStatus(data.message)
          setIsLoading(false)
          eventSource.close()
          eventSourceRef.current = null
          break
        case 'error':
          setStatus(`Error: ${data.message}`)
          setIsLoading(false)
          eventSource.close()
          eventSourceRef.current = null
          break
      }
    }

    eventSource.onerror = () => {
      setStatus("Connection error")
      setIsLoading(false)
      eventSource.close()
      eventSourceRef.current = null
    }
  }

  const progressPercentage = progress ? Math.round((progress.step / progress.total) * 100) : 0

  return (
    <div className="flex flex-col items-center justify-center h-screen">
      <div className="flex flex-col items-center justify-center max-w-md w-full px-4">
        <h1 className="text-3xl font-bold mb-2">Click here to process a run</h1>
        <span className="text-md text-gray-500 mb-4">Real-time progress via SSE</span>
        
        <button 
          className="bg-blue-500 text-white p-2 rounded-md hover:bg-blue-600 disabled:opacity-50 mb-6" 
          onClick={handleProcessRun}
          disabled={isLoading}
        >
          {isLoading ? "Processing..." : "Process Run"}
        </button>
        
        {progress && (
          <div className="w-full mb-4">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>Step {progress.step} of {progress.total}</span>
              <span>{progressPercentage}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2.5">
              <div 
                className="bg-blue-600 h-2.5 rounded-full transition-all duration-300" 
                style={{ width: `${progressPercentage}%` }}
              ></div>
            </div>
          </div>
        )}
        
        {status && (
          <div className="mt-4 text-sm text-white-300 text-center">
            {status}
          </div>
        )}
        {codename && (
          <div className="mt-4 text-sm text-cyan-500 text-center">
          {codename && <span className="text-blue-250 ml-2">Codename:<span className="text-yellow-500">{codename}</span></span>}
          </div>
        )}
      </div>
    </div>
  );
}
