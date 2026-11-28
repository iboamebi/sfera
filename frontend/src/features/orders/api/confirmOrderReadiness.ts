import { http } from "../../../shared/api/http";
import { mapOrder } from "./orderMapper";
import type { OrderApiDto } from "./types";
import type { OrderRead } from "../model/types";

export async function confirmOrderReadiness(
  orderId: string,
): Promise<OrderRead> {
  const response = await http.post<OrderApiDto>(
    `/orders/${orderId}/confirm-readiness`,
  );

  return mapOrder(response.data);
}
