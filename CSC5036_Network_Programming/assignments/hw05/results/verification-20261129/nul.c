#define main application_main
#include "Assignment-5/server_app/main.c"
#undef main
extern uint8_t *process_json_request(rpc_server_t *, uint8_t *);
int main(void) {rpc_server_t *s=rpc_server_create(1);rpc_server_register_function(s,"echo",handle_echo);uint8_t *r=process_json_request(s,(uint8_t*)"{\"function\":\"echo\",\"args\":[\"a\\u0000b\"]}");puts((char*)r+4);free(r);free(s);}
