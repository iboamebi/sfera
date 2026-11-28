import {
  Button,
  Card,
  CardContent,
  Stack,
  Typography,
} from "@mui/material";
import { useNavigate, useParams } from "react-router";

import { useCurrentUser } from "../../features/auth/model/useCurrentUser";
import { useOrder } from "../../features/orders/model/useOrder";
import { OrderActions } from "../../features/orders/ui/OrderActions";
import { OrderDetails } from "../../features/orders/ui/OrderDetails";
import { OrderReadinessAction } from "../../features/orders/ui/OrderReadinessAction";
import { useOrderReadiness } from "../../features/orders/model/useOrderReadiness";
import { OrderError } from "../../features/orders/ui/OrderError";

export function OrderPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const navigate = useNavigate();
  const requestedReturnTo = new URLSearchParams(window.location.search).get("returnTo");
  const returnTo = requestedReturnTo === "/verifications" ? "/verifications" : "/orders";
  const { data: currentUser } = useCurrentUser();
  const { data, error, isLoading } = useOrder(orderId ?? "");
  const readinessQuery = useOrderReadiness(
    orderId ?? "",
    data?.status === "IN_WORK",
  );

  if (isLoading) {
    return <Typography>Loading...</Typography>;
  }

  if (error) {
    return <OrderError />;
  }

  if (!data) {
    return null;
  }

  return (
    <Stack spacing={3}>
      <Button
        variant="outlined"
        onClick={() => navigate(returnTo)}
        sx={{ alignSelf: "flex-start" }}
      >
        {returnTo === "/verifications" ? "Назад к поверкам" : "Назад к заказам"}
      </Button>

      <OrderDetails order={data} />

      {data.status === "IN_WORK" && (
        <Card variant="outlined">
          <CardContent>
            <Stack spacing={1.5}>
              <Typography variant="h6">Готовность к выдаче</Typography>
              <OrderReadinessAction
                order={data}
                readiness={readinessQuery.data}
                isLoading={readinessQuery.isLoading}
                isError={readinessQuery.isError}
                canConfirm={["admin", "technician", "metrologist"].includes(
                  currentUser?.role ?? "",
                )}
              />
            </Stack>
          </CardContent>
        </Card>
      )}

      {data.status === "NEW" && (
        <Card variant="outlined">
          <CardContent>
            <Stack spacing={1.5}>
              <Typography variant="h6">Регистрация заказа</Typography>
              <Typography color="text.secondary" variant="body2">
                Отдельное действие: переводит заказ в зарегистрированное состояние.
              </Typography>
              <OrderActions order={data} />
            </Stack>
          </CardContent>
        </Card>
      )}
    </Stack>
  );
}
