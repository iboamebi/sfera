import { Alert, Box, Paper, Stack, Typography } from "@mui/material";
import { useNavigate } from "react-router";

import { useLogin } from "../../features/auth/model/useLogin";
import type { LoginFormValues } from "../../features/auth/model/schema";
import { LoginForm } from "../../features/auth/ui/LoginForm";

export function LoginPage() {
  const navigate = useNavigate();
  const { mutate, isPending, error } = useLogin();

  const handleSubmit = (data: LoginFormValues) => {
    mutate(data, {
      onSuccess: (user) =>
        navigate(user.mustChangePassword ? "/change-password" : "/", {
          replace: true,
        }),
    });
  };

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxSizing: "border-box",
        px: 2,
        py: 4,
        bgcolor: "background.default",
      }}
    >
      <Paper
        variant="outlined"
        sx={{
          width: "100%",
          maxWidth: 420,
          boxSizing: "border-box",
          p: { xs: 3, sm: 4 },
          borderRadius: 3,
        }}
      >
        <Stack spacing={3}>
          <Stack spacing={0.75} sx={{ textAlign: "center" }}>
            <Typography variant="h5" sx={{ fontWeight: 700 }}>
              ООО «Сфера»
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Вход в систему
            </Typography>
          </Stack>

          {error && (
            <Alert severity="error">
              Не удалось выполнить вход. Проверьте имя пользователя и пароль.
            </Alert>
          )}

          <LoginForm onSubmit={handleSubmit} isPending={isPending} />
        </Stack>
      </Paper>
    </Box>
  );
}
