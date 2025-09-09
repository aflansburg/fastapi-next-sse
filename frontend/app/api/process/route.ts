export async function GET() {
  try {
    const response = await fetch("http://localhost:3001/runs")
    const data = await response.json()
    return Response.json(data.runs)
  } catch (error) {
    return Response.json({ error: "Failed to fetch process runs" }, { status: 500 })
  }
}