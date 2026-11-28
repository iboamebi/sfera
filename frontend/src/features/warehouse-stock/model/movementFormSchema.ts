import { z } from "zod";

export const warehouseMovementFormSchema = z.object({
  movementType: z.enum(["RECEIPT", "ISSUE", "RESERVATION", "RELEASE"]),
  materialId: z.string().min(1, "Выберите материал"),
  quantity: z.number().positive("Количество должно быть больше нуля"),
  orderId: z.string().optional(),
  comment: z.string().optional(),
});

export type WarehouseMovementFormValues = z.infer<
  typeof warehouseMovementFormSchema
>;
