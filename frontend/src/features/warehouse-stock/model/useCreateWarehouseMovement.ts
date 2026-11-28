import { useMutation, useQueryClient } from "@tanstack/react-query";

import {
  createWarehouseMovement,
  type CreateWarehouseMovementData,
} from "../api/createWarehouseMovement";
import { warehouseMovementKeys } from "../queries/useWarehouseMovements";
import { warehouseStockKeys } from "../queries/useWarehouseStock";

export function useCreateWarehouseMovement() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createWarehouseMovement,
    onSuccess: (_movement, variables) => {
      queryClient.invalidateQueries({
        queryKey: warehouseStockKeys.byWarehouse(variables.warehouseId),
      });
      queryClient.invalidateQueries({
        queryKey: warehouseMovementKeys.byWarehouse(variables.warehouseId),
      });
    },
  });
}
