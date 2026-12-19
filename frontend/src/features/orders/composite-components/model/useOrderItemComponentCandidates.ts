import { useQuery } from "@tanstack/react-query";

import { getOrderItemComponentCandidates } from "../api/getOrderItemComponentCandidates";

export function useOrderItemComponentCandidates(
  orderId: string,
  itemId: string,
) {
  return useQuery({
    queryKey: ["orders", orderId, "items", itemId, "component-candidates"],
    queryFn: () => getOrderItemComponentCandidates(orderId, itemId),
    enabled: Boolean(orderId && itemId),
  });
}
