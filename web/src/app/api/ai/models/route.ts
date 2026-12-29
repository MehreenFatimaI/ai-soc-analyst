import { forwardToAi } from "@/lib/analysis-api";

export function GET(request: Request) {
  return forwardToAi(request, "/v1/models");
}
