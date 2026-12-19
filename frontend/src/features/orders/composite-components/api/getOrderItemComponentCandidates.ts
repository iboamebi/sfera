import { http } from "../../../../shared/api/http";

import type { OrderItemComponentCandidate } from "../../model/types";

interface OrderItemComponentCandidateApiDto {
  id: string;
  name: string | null;
  serial_number: string;
  instrument_type_id: string;
}

export async function getOrderItemComponentCandidates(
  orderId: string,
  itemId: string,
): Promise<OrderItemComponentCandidate[]> {
  const response = await http.get<OrderItemComponentCandidateApiDto[]>(
    `/orders/${orderId}/items/${itemId}/component-candidates`,
  );

  return response.data.map((candidate) => ({
    id: candidate.id,
    name: candidate.name,
    serialNumber: candidate.serial_number,
    instrumentTypeId: candidate.instrument_type_id,
  }));
}
