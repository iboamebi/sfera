import { http } from "../../../../shared/api/http";
import { mapOrder } from "../../api/orderMapper";
import type { OrderApiDto } from "../../api/types";
import type { OrderRead } from "../../model/types";

export async function updateOrderItemComponents(
  orderId: string,
  itemId: string,
  instrumentIds: string[],
): Promise<OrderRead> {
  const response = await http.put<OrderApiDto>(
    `/orders/${orderId}/items/${itemId}/components`,
    { instrument_ids: instrumentIds },
  );

  return mapOrder(response.data);
}
