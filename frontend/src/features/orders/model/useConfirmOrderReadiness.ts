import { useMutation, type UseMutationOptions } from "@tanstack/react-query";

import { confirmOrderReadiness } from "../api/confirmOrderReadiness";
import type { OrderRead } from "./types";

export function useConfirmOrderReadiness(
  options?: UseMutationOptions<OrderRead, Error, string>,
) {
  return useMutation({
    mutationFn: (orderId: string) => confirmOrderReadiness(orderId),
    ...options,
  });
}
