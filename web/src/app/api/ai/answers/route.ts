import { forwardToAi } from "@/lib/analysis-api";

export function POST(request: Request) {
  return forwardToAi(request, "/v1/answers");
}
