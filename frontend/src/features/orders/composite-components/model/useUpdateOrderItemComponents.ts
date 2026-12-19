import { useMutation, useQueryClient } from "@tanstack/react-query";

import type { OrderRead } from "../../model/types";
import { updateOrderItemComponents } from "../api/updateOrderItemComponents";

export function useUpdateOrderItemComponents(orderId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      itemId,
      instrumentIds,
    }: {
      itemId: string;
      instrumentIds: string[];
    }) => updateOrderItemComponents(orderId, itemId, instrumentIds),
    onSuccess: (order: OrderRead) => {
      queryClient.setQueryData(["orders", orderId], order);
    },
  });
}
