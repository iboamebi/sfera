import { useQuery } from "@tanstack/react-query";

import { getOrderReadiness } from "../api/getOrderReadiness";

export function useOrderReadiness(orderId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["orders", orderId, "readiness"],
    queryFn: () => getOrderReadiness(orderId),
    enabled: Boolean(orderId) && enabled,
    refetchInterval: enabled ? 30_000 : false,
  });
}
