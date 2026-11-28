import { zodResolver } from "@hookform/resolvers/zod";
import {
  Alert,
  Button,
  MenuItem,
  Stack,
  TextField,
} from "@mui/material";
import { useForm } from "react-hook-form";

import { useMaterials } from "../../materials/model/useMaterials";
import { useOrders } from "../../orders/model/useOrders";
import { useCreateWarehouseMovement } from "../model/useCreateWarehouseMovement";
import {
  warehouseMovementFormSchema,
  type WarehouseMovementFormValues,
} from "../model/movementFormSchema";

interface WarehouseMovementFormProps {
  warehouseId: string;
}

const movementLabels = {
  RECEIPT: "Поступление",
  ISSUE: "Выдача",
  RESERVATION: "Резервирование",
  RELEASE: "Снятие резерва",
} as const;

export function WarehouseMovementForm({
  warehouseId,
}: WarehouseMovementFormProps) {
  const mutation = useCreateWarehouseMovement();
  const {
    data: materials = [],
    isLoading: isMaterialsLoading,
    isError: isMaterialsError,
  } = useMaterials();
  const {
    data: orders = [],
    isLoading: isOrdersLoading,
    isError: isOrdersError,
  } = useOrders();

  const {
    register,
    handleSubmit,
    watch,
    reset,
    formState: { errors },
  } = useForm<WarehouseMovementFormValues>({
    resolver: zodResolver(warehouseMovementFormSchema),
    defaultValues: {
      movementType: "RECEIPT",
      materialId: "",
      quantity: undefined,
      orderId: "",
      comment: "",
    },
  });

  const movementType = watch("movementType");
  const needsOrder =
    movementType === "ISSUE" ||
    movementType === "RESERVATION" ||
    movementType === "RELEASE";

  const onSubmit = (values: WarehouseMovementFormValues) => {
    mutation.mutate(
      {
        warehouseId,
        materialId: values.materialId,
        movementType: values.movementType,
        quantity: values.quantity,
        orderId: values.orderId || undefined,
        comment: values.comment,
      },
      {
        onSuccess: () => {
          reset({
            movementType: values.movementType,
            materialId: "",
            quantity: undefined,
            orderId: "",
            comment: "",
          });
        },
      },
    );
  };

  return (
    <Stack spacing={2} sx={{ mb: 3 }}>
      <form onSubmit={handleSubmit(onSubmit)}>
        <Stack spacing={2}>
          <TextField
            select
            label="Операция"
            {...register("movementType")}
            disabled={mutation.isPending}
          >
            {Object.entries(movementLabels).map(([value, label]) => (
              <MenuItem key={value} value={value}>
                {label}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Материал"
            {...register("materialId")}
            error={Boolean(errors.materialId)}
            helperText={
              errors.materialId?.message ??
              (isMaterialsError ? "Не удалось загрузить материалы" : undefined)
            }
            disabled={
              mutation.isPending || isMaterialsLoading || isMaterialsError
            }
          >
            {materials
              .filter((material) => !material.archived)
              .map((material) => (
                <MenuItem key={material.id} value={material.id}>
                  {material.name}
                  {material.article ? ` — ${material.article}` : ""}
                </MenuItem>
              ))}
          </TextField>

          <TextField
            label="Количество"
            type="number"
            slotProps={{
              input: {
                inputProps: { min: 0, step: 0.001 },
              },
            }}
            {...register("quantity", { valueAsNumber: true })}
            error={Boolean(errors.quantity)}
            helperText={errors.quantity?.message}
            disabled={mutation.isPending}
          />

          {needsOrder && (
            <TextField
              select
              label="Заказ (необязательно)"
              {...register("orderId")}
              error={Boolean(errors.orderId)}
              helperText={
                errors.orderId?.message ??
                (isOrdersError ? "Не удалось загрузить заказы" : undefined)
              }
              disabled={mutation.isPending || isOrdersLoading || isOrdersError}
            >
              <MenuItem value="">Без заказа</MenuItem>
              {orders
                .filter((order) => !order.archived)
                .map((order) => (
                  <MenuItem key={order.id} value={order.id}>
                    {order.number} — {order.customerName}
                  </MenuItem>
                ))}
            </TextField>
          )}

          <TextField
            label="Комментарий"
            multiline
            minRows={2}
            {...register("comment")}
            disabled={mutation.isPending}
          />

          {mutation.isError && (
            <Alert severity="error">
              Не удалось выполнить складскую операцию.
            </Alert>
          )}

          <Button
            type="submit"
            variant="contained"
            disabled={
              mutation.isPending ||
              isMaterialsLoading ||
              isMaterialsError ||
              (needsOrder && (isOrdersLoading || isOrdersError))
            }
          >
            {mutation.isPending ? "Выполнение..." : "Выполнить операцию"}
          </Button>
        </Stack>
      </form>
    </Stack>
  );
}
