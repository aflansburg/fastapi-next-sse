// proxy route for SSE
export async function GET() {
  try {
    // connet to backend fastapi SSE stream
    const response = await fetch("http://localhost:3001/runs-stream")
    
    if (!response.ok) {
      throw new Error(`FastAPI responded with status: ${response.status}`)
    }

    // proxies to client
    let reader: ReadableStreamDefaultReader<Uint8Array> | null = null
    
    const stream = new ReadableStream({
      start(controller) {
        reader = response.body?.getReader() || null
        
        if (!reader) {
          controller.error(new Error('No response body from FastAPI'))
          return
        }

        const pump = async () => {
          try {
            while (true) {
              const { done, value } = await reader!.read()
              
              if (done) {
                controller.close()
                break
              }
              
              // forward chunk to client
              controller.enqueue(value)
            }
          } catch (error) {
            console.error('Stream error:', error)
            controller.error(error)
          } finally {
            reader?.releaseLock()
          }
        }

        pump()
      },
      
      cancel() {
        // clean up clean up everybody clean up
        reader?.cancel()
      }
    })
    
    return new Response(stream, {
      headers: {
        'Content-Type': 'text/event-stream',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
      }
    })
    
  } catch (error) {
    console.error('Error connecting to FastAPI:', error)
    
    // error stream ( this doesn't surface anything from FastAPI )
    const errorStream = new ReadableStream({
      start(controller) {
        const encoder = new TextEncoder()
        controller.enqueue(
          encoder.encode(`data: ${JSON.stringify({ 
            type: 'error', 
            message: 'Failed to connect to FastAPI stream' 
          })}\n\n`)
        )
        controller.close()
      }
    })
    
    return new Response(errorStream, {
      headers: {
        'Content-Type': 'text/event-stream',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
      }
    })
  }
}