import { http } from "../../../shared/api/http";

export interface OrderReadiness {
  orderId: string;
  canConfirm: boolean;
  blockers: string[];
}

interface OrderReadinessApiDto {
  order_id: string;
  can_confirm: boolean;
  blockers: string[];
}

export async function getOrderReadiness(
  orderId: string,
): Promise<OrderReadiness> {
  const response = await http.get<OrderReadinessApiDto>(
    `/orders/${orderId}/readiness`,
  );

  return {
    orderId: response.data.order_id,
    canConfirm: response.data.can_confirm,
    blockers: response.data.blockers,
  };
}
