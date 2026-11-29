#include "../include/rpc_server_stub.h"
#include "../include/rpc_connection.h"
#include "../include/cJSON.h"
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <stdbool.h>
#include <stdlib.h>
#include <stdint.h>

/**
 * TODO: Implement the process_json_request function
 * This function processes a JSON-encoded RPC request and produces a response.
 * Your implementation should:
 * 1. Parse the incoming JSON string using cJSON
 * 2. Validate the request format has "function" and "args" fields
 * 3. Extract the function name and arguments
 * 4. Look up the function in the registry
 * 5. Execute the function with the provided arguments
 * 6. Build a response JSON with the result
 * 7. Handle errors at each stage and create appropriate error responses
 * 8. Serialize the response JSON and add length prefix
 * 
 * @param server          Pointer to the RPC server instance containing the function registry
 * @param request_json_str Pointer to the raw request bytes (JSON string). It should be a null-terminated string.
 * @return                Pointer to malloc'd buffer containing length-prefixed JSON response, 
 *                        which is a 4 byte length prefix (network byte order) followed by the null-terminated JSON string,
 *                        or NULL on catastrophic failure. Caller must free() the result.
 */
uint8_t *process_json_request(rpc_server_t *server, uint8_t *request_json_str) {
    /* cJSON strings are NUL terminated: reject an unrepresentable escaped NUL
       rather than silently truncate a function name, argument, or object key.
       Skip escaped backslashes so the literal text "\u0000" remains valid. */
    bool supported = request_json_str != NULL;
    if (request_json_str) {
        for (const char *p = (const char *)request_json_str; *p; ++p) {
            if (*p == '\\') {
                if (strncmp(p, "\\u0000", 6) == 0) { supported = false; break; }
                if (p[1]) ++p;
            }
        }
    }
    cJSON *request = supported
        ? cJSON_ParseWithOpts((char *)request_json_str, NULL, 1) : NULL;
    cJSON *result = NULL;
    const char *error = "Execution error: invalid request";
    cJSON *name = cJSON_GetObjectItemCaseSensitive(request, "function");
    cJSON *args = cJSON_GetObjectItemCaseSensitive(request, "args");
    if (server && cJSON_IsObject(request) && cJSON_IsString(name) && cJSON_IsArray(args)) {
        error = "Function not found";
        for (int i = 0; i < server->registry_size; ++i) {
            if (strcmp(server->registry_name[i], name->valuestring) == 0) {
                result = server->registry_handler[i](args);
                error = "Execution error: invalid arguments or execution failed";
                break;
            }
        }
    }
    cJSON *response = cJSON_CreateObject();
    if (!response || !cJSON_AddStringToObject(response, "status", result ? "success" : "error")) {
        cJSON_Delete(result); cJSON_Delete(request); cJSON_Delete(response);
        return NULL;
    }
    if (result) {
        if (!cJSON_AddItemToObject(response, "result", result)) {
            cJSON_Delete(result); cJSON_Delete(request); cJSON_Delete(response);
            return NULL;
        }
    } else if (!cJSON_AddStringToObject(response, "message", error)) {
        cJSON_Delete(request); cJSON_Delete(response); return NULL;
    }
    char *json = cJSON_PrintUnformatted(response);
    cJSON_Delete(response);
    cJSON_Delete(request);
    if (!json) return NULL;
    size_t length = strlen(json);
    if (length > UINT32_MAX || length > SIZE_MAX - 5) { free(json); return NULL; }
    uint8_t *frame = malloc(length + 5);
    if (frame) {
        uint32_t network_length = htonl((uint32_t)length);
        memcpy(frame, &network_length, 4);
        memcpy(frame + 4, json, length + 1);
    }
    free(json);
    return frame;
}

/**
 * TODO: Implement the handle_client function
 * 
 * This function handles communication with a connected client.
 * Your implementation should:
 * 1. Enter a loop to process client requests while connection is open
 * 2. Read the length prefix and request payload
 * 3. Process the request using process_json_request
 * 4. Send the response back to the client
 * 5. Handle connection errors and processing errors appropriately
 * 6. Send error responses to the client when possible
 * 
 * @param server Pointer to the RPC server instance
 * @param fd     Socket file descriptor for the connected client
 * @return       true if client handled successfully, false if there was a critical error
 */
bool handle_client(rpc_server_t *server, int fd) {
    connection_t connection = { .fd = fd, .open = fd >= 0 };
    bool ok = true;
    while (connection.open) {
        uint32_t *prefix = connection_receive_length_prefix(&connection);
        if (!prefix) break;
        size_t length = *prefix;
        free(prefix);
        /* Keep room for the local terminator; it is not transmitted. */
        if (length == SIZE_MAX) { ok = false; break; }
        uint8_t *request = connection_receive_data(&connection, length);
        if (!request) { ok = false; break; }
        uint8_t *terminated = realloc(request, length + 1);
        if (!terminated) { free(request); ok = false; break; }
        terminated[length] = 0;
        /* Embedded NUL cannot be represented by cJSON's string API. */
        if (memchr(terminated, 0, length)) terminated[0] = 0;
        uint8_t *response = process_json_request(server, terminated);
        free(terminated);
        if (!response) { ok = false; break; }
        uint32_t response_length;
        memcpy(&response_length, response, 4);
        ok = connection_send_data(&connection, response, (size_t)ntohl(response_length) + 4);
        free(response);
        if (!ok) break;
    }
    connection_close(&connection);
    return ok;
}


/**
 * Helper function to set up a listening socket on the specified port.
 * This function creates a socket, binds it to the given port, and starts listening.
 * It returns the file descriptor of the listening socket, or -1 on failure.
 * 
 * @param port Port number to listen on
 * @return     File descriptor of the listening socket, or -1 on failure
 */
int setup_listening_socket(int port) {
    int sockfd = socket(AF_INET, SOCK_STREAM, 0);
    if (sockfd < 0) {
        fprintf(stderr, "socket() failed: %s\n", strerror(errno));
        return -1;
    }

    // Allow reusing the address (helpful for quick restarts)
    int optval = 1;
    if (setsockopt(sockfd, SOL_SOCKET, SO_REUSEADDR, &optval, sizeof(optval)) < 0) {
        close(sockfd);
        fprintf(stderr, "setsockopt(SO_REUSEADDR) failed: %s\n", strerror(errno));
        return -1;
    }

    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = htonl(INADDR_ANY); // Listen on all interfaces
    server_addr.sin_port = htons(port);

    if (bind(sockfd, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        close(sockfd);
        fprintf(stderr, "bind() failed: %s\n", strerror(errno));
        return -1;
    }

    // Start listening, allow a backlog of connections (e.g., 10)
    if (listen(sockfd, 10) < 0) {
        close(sockfd);
        fprintf(stderr, "listen() failed: %s\n", strerror(errno));
        return -1;
    }

    return sockfd;
}


/**
 * Helper function to create a new RPC server instance.
 * This function allocates and initializes a new rpc_server_t structure.
 * The server is initialized with the specified port and default values for other fields.
 * 
 * @param port Port number for the server to listen on
 * @return     Pointer to the newly created rpc_server_t instance, or NULL on failure
 */
rpc_server_t* rpc_server_create(int port) {
    rpc_server_t *server = malloc(sizeof(rpc_server_t));
    server->listen_fd = -1;
    server->port = port;
    server->running = false;
    server->registry_size = 0;
    return server;
}

/**
 * Helper function to destroy an RPC server instance.
 * This function ensures that the server is stopped and any open sockets are closed before freeing the server structure.
 * 
 * @param server Pointer to the rpc_server_t instance to destroy
 */
void rpc_server_destroy(rpc_server_t *server) {
    // Ensure the server is stopped and socket is closed before destroying
    if (server->running) {
        shutdown(server->listen_fd, SHUT_RDWR);
        close(server->listen_fd);
        server->running = false;
    }
}

/**
 * TODO: Implement the rpc_server_start function
 * 
 * This function starts the RPC server and listens for incoming connections.
 * Your implementation should:
 * 1. Check if server is already running
 * 2. Set up a listening socket using setup_listening_socket()
 * 3. Enter an accept loop to handle client connections
 * 4. For each connection, create a connection_t object and handle client requests
 * 5. Handle errors and allow for graceful shutdown (e.g., on SIGINT)
 * 6. Clean up resources when server is stopped
 * 
 * @param server Pointer to the RPC server instance
 */
void rpc_server_start(rpc_server_t *server) {
    if (!server || server->running) return;
    server->listen_fd = setup_listening_socket(server->port);
    if (server->listen_fd < 0) return;
    server->running = true;
    while (server->running) {
        int fd = accept(server->listen_fd, NULL, NULL);
        if (fd < 0) {
            if (errno == EINTR) continue;
            break;
        }
        handle_client(server, fd);
    }
    if (server->running) close(server->listen_fd);
    server->listen_fd = -1;
    server->running = false;
}


/**
 * TODO: Implement the rpc_server_register_function function
 * 
 * This function allows clients to register functions that can be called remotely.
 * Your implementation should:
 * 1. Check if server is already running (should not register while running)
 * 2. Check if function with the same name already exists (print warning)
 * 3. Store the function name and handler in the server's registry
 * 4. Print confirmation message
 * 
 * @param server  Pointer to the RPC server instance
 * @param name    Name of the function to register (string)
 * @param handler Function pointer to the handler that takes a cJSON* argument and returns a
 *              cJSON* response. 
 * @return        true if registration is successful, false if server is running or registry is full
 */
bool rpc_server_register_function(rpc_server_t *server, char *name, cJSON* (*handler)(cJSON*)) {
    if (!server || server->running || !name || !*name || !handler ||
        server->registry_size >= MAX_REGISTRY_SIZE) return false;
    for (int i = 0; i < server->registry_size; ++i) {
        if (strcmp(server->registry_name[i], name) == 0) {
            fprintf(stderr, "Function already registered: %s\n", name);
            return false;
        }
    }
    /* Names are borrowed; the caller keeps them alive for the server lifetime. */
    int i = server->registry_size++;
    server->registry_name[i] = name;
    server->registry_handler[i] = handler;
    return true;
}
