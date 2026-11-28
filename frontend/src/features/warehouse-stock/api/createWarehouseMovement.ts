import { http } from "../../../shared/api/http";
import type { WarehouseMovementApiDto, WarehouseMovementType } from "./warehouseMovementApi";

export interface CreateWarehouseMovementData {
  warehouseId: string;
  materialId: string;
  movementType: WarehouseMovementType;
  quantity: number;
  orderId?: string;
  comment?: string;
}

export async function createWarehouseMovement(
  data: CreateWarehouseMovementData,
): Promise<WarehouseMovementApiDto> {
  const response = await http.post<WarehouseMovementApiDto>(
    "/warehouse-movements/",
    {
      warehouse_id: data.warehouseId,
      material_id: data.materialId,
      movement_type: data.movementType,
      quantity: data.quantity,
      order_id: data.orderId || null,
      comment: data.comment?.trim() || null,
    },
  );

  return response.data;
}
