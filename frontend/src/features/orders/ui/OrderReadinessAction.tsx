import { Alert, Button, List, ListItem, Stack, Typography } from "@mui/material";
import { useQueryClient } from "@tanstack/react-query";

import type { OrderReadiness } from "../api/getOrderReadiness";
import type { OrderRead } from "../model/types";
import { useConfirmOrderReadiness } from "../model/useConfirmOrderReadiness";

interface OrderReadinessActionProps {
  order: OrderRead;
  readiness: OrderReadiness | undefined;
  isLoading: boolean;
  isError: boolean;
  canConfirm: boolean;
}

export function OrderReadinessAction({
  order,
  readiness,
  isLoading,
  isError,
  canConfirm,
}: OrderReadinessActionProps) {
  const queryClient = useQueryClient();
  const mutation = useConfirmOrderReadiness({
    onSuccess: (updatedOrder) => {
      queryClient.setQueryData(["orders", updatedOrder.id], updatedOrder);
      queryClient.invalidateQueries({ queryKey: ["orders"] });
      queryClient.invalidateQueries({
        queryKey: ["orders", updatedOrder.id, "readiness"],
      });
    },
    onError: () => {
      queryClient.invalidateQueries({
        queryKey: ["orders", order.id, "readiness"],
      });
    },
  });

  if (isLoading) {
    return <Typography color="text.secondary">Проверка готовности к выдаче...</Typography>;
  }

  if (isError || !readiness) {
    return <Alert severity="error">Не удалось проверить готовность заказа к выдаче.</Alert>;
  }

  if (!readiness.canConfirm) {
    return (
      <Alert severity="warning">
        <Stack spacing={1}>
          <Typography variant="subtitle2">Заказ пока не готов к выдаче</Typography>
          <List dense disablePadding>
            {readiness.blockers.map((blocker) => (
              <ListItem key={blocker} sx={{ display: "list-item", py: 0 }}>
                {blocker}
              </ListItem>
            ))}
          </List>
        </Stack>
      </Alert>
    );
  }

  if (!canConfirm) {
    return (
      <Alert severity="info">
        Все заказанные операции выполнены. Ожидается подтверждение готовности
        уполномоченным сотрудником.
      </Alert>
    );
  }

  return (
    <Stack spacing={1} sx={{ alignItems: "flex-start" }}>
      <Alert severity="success">
        Все заказанные операции выполнены. Требуется подтверждение сотрудника.
      </Alert>
      <Button
        variant="contained"
        onClick={() => mutation.mutate(order.id)}
        disabled={mutation.isPending}
      >
        {mutation.isPending ? "Подтверждение..." : "Подтвердить готовность к выдаче"}
      </Button>
      {mutation.isError && (
        <Alert severity="error">
          Не удалось подтвердить готовность. Обновите данные и повторите попытку.
        </Alert>
      )}
    </Stack>
  );
}
