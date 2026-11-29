#define main application_main
#include "Assignment-5/server_app/main.c"
#undef main
#include <assert.h>
#include <sys/socket.h>
#include <unistd.h>
#include <pthread.h>
#include <arpa/inet.h>
extern uint8_t *process_json_request(rpc_server_t *, uint8_t *);
static void *writer(void *v) {
    connection_t *c=v;
    unsigned char *data=malloc(1024*1024); assert(data); memset(data,42,1024*1024);
    assert(connection_send_data(c,data,1024*1024)); free(data); return NULL;
}
int main(void) {
 const char *calls[] = {"[1,2]", "[\"Tester\"]", "[1e-300]", "[]", "[7,2]", "[[1,2,3]]", "[{\"name\":\"Alice\",\"age\":23,\"is_student\":true}]", "[[\"A\",\"B\"]]"};
 cJSON *(*handlers[])(cJSON*) = {handle_add,handle_greet,handle_is_positive,handle_no_return,handle_divide,handle_sum_array,handle_process_person,handle_get_greetings};
 for(int k=0;k<100;k++)for(int i=0;i<8;i++){cJSON *a=cJSON_Parse(calls[i]);assert(a);cJSON *r=handlers[i](a);assert(r);cJSON_Delete(r);cJSON_Delete(a);}

 rpc_server_t *s=rpc_server_create(5001);assert(s);
 assert(!rpc_server_register_function(NULL,"x",handle_echo));
 assert(rpc_server_register_function(s,"echo",handle_echo));
 assert(!rpc_server_register_function(s,"echo",handle_echo));
 s->running=true;assert(!rpc_server_register_function(s,"x",handle_echo));s->running=false;
 char names[MAX_REGISTRY_SIZE][12];
 for(int i=1;i<MAX_REGISTRY_SIZE;i++){snprintf(names[i],12,"f%d",i);assert(rpc_server_register_function(s,names[i],handle_echo));}
 assert(!rpc_server_register_function(s,"full",handle_echo));
 for(int i=0;i<1000;i++){
  uint8_t *p=process_json_request(s,(uint8_t*)"{\"function\":\"echo\",\"args\":[{\"x\":[1,null,\"hi\"]}]}");assert(p);
  uint32_t len;memcpy(&len,p,4);assert(ntohl(len)==strlen((char*)p+4));free(p);
  p=process_json_request(s,(uint8_t*)"{");assert(p);free(p);
 }
 rpc_server_destroy(s);free(s);
 int fd[2];assert(socketpair(AF_UNIX,SOCK_STREAM,0,fd)==0);
 int small=1024;setsockopt(fd[0],SOL_SOCKET,SO_SNDBUF,&small,sizeof small);
 connection_t a={fd[0],true},b={fd[1],true};pthread_t t;assert(pthread_create(&t,NULL,writer,&a)==0);
 unsigned char *data=connection_receive_data(&b,1024*1024);assert(data);
 for(int i=0;i<1024*1024;i++)assert(data[i]==42);
 free(data);pthread_join(t,NULL);connection_close(&a);assert(connection_receive_data(&b,1)==NULL);connection_close(&b);
 assert(socketpair(AF_UNIX,SOCK_STREAM,0,fd)==0);a=(connection_t){fd[0],true};close(fd[1]);
 unsigned char byte=1;assert(!connection_send_data(&a,&byte,1));assert(!a.open);
 puts("PASS registry boundaries, JSON ownership 2000 calls, partial I/O 1 MiB, EOF, failed send (ASan/UBSan/LSan)");
}
