#include "../include/rpc_connection.h"
#include <unistd.h> // For close(), read(), write()
#include <sys/socket.h> // For send(), recv()
#include <arpa/inet.h> // For ntohl()

#include <string.h> // For strerror
#include <errno.h>  // For errno
#include <stdio.h> // For error reporting
#include <stdlib.h> // For malloc, free

// Create a new connection object for the given socket file descriptor.
// The connection is considered open if the socket_fd is valid (non-negative).
connection_t *connection_create(int socket_fd) {
    connection_t *connection = malloc(sizeof(connection_t));
    connection->fd = socket_fd;
    connection->open = socket_fd >= 0;
    return connection;
}

// Destroy the connection object, ensuring that any open connection is properly closed first.
void connection_destroy(connection_t *connection) {
    if (connection->open) {
        connection_close(connection);
    }
}

// Close the connection if it is open.
// This will close the underlying socket and mark the connection as closed.
void connection_close(connection_t *connection) {
    if (connection->open) {
        while (close(connection->fd) == -1) {
            if (errno == EINTR) {
                continue; // Retry if interrupted by a signal
            }
            fprintf(stderr, "Error closing socket: %s\n", strerror(errno));
            break;
        }
        connection->fd = -1;
        connection->open = false;
    }
}

// --- Core I/O Operations ---

/**
 * TODO: Implement the connection_receive_data function
 * 
 * This function receives a specific number of bytes from the connection.
 * Key concepts to implement:
 * 1. Check if the connection is open
 * 2. Allocate a buffer of the requested size
 * 3. Receive exactly the requested number of bytes
 * 4. Handle partial receives and retry as needed
 * 5. Handle errors and connection closures
 * 6. Return received data as an array (malloc'd buffer) that the caller is responsible for freeing
 * 
 * @param connection Pointer to the connection object
 * @param num_bytes Number of bytes to receive
 * @return Pointer to a malloc'd buffer containing the received data, or NULL on failure
 */
uint8_t *connection_receive_data(connection_t *connection, size_t num_bytes) {
    if (!connection || !connection->open) return NULL;
    uint8_t *data = malloc(num_bytes ? num_bytes : 1);
    if (!data) return NULL;
    size_t offset = 0;
    while (offset < num_bytes) {
        ssize_t n = recv(connection->fd, data + offset, num_bytes - offset, 0);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) {
            free(data);
            connection_close(connection);
            return NULL;
        }
        offset += (size_t)n;
    }
    return data;
}


/**
 * TODO: Implement the connection_receive_length_prefix function
 * 
 * This function receives a 4-byte length prefix and converts it from network byte order.
 * Key concepts to implement:
 * 1. Receive exactly 4 bytes using receive_data
 * 2. Convert from network byte order (big-endian) to host byte order using ntohl
 * 3. Handle errors and connection closures
 * 
 * @param connection Pointer to the connection object
 * @return Pointer to a malloc'd uint32_t containing the length (converted from network byte order to host byte order), or NULL on failure
 */
uint32_t *connection_receive_length_prefix(connection_t *connection) {
    uint32_t *length = (uint32_t *)connection_receive_data(connection, sizeof(uint32_t));
    if (length) *length = ntohl(*length);
    return length;
}

/**
 * TODO: Implement the connection_send_data function
 * 
 * This function sends data over the connection.
 * Key concepts to implement:
 * 1. Check if the connection is open
 * 2. Send all bytes in the data array
 * 3. Handle partial sends and retry as needed
 * 4. Handle errors appropriately (including EINTR interruptions)
 * 5. Mark connection as closed and return NULL on failure
 * 
 * @param connection Pointer to the connection object
 * @param data Pointer to the data buffer to send
 * @param num_bytes Number of bytes to send from the data buffer
 * @return true on success, false on failure (e.g., if the connection is not open or if a send error occurs)
 */
bool connection_send_data(connection_t *connection, uint8_t *data, size_t num_bytes) {
    if (!connection || !connection->open || (!data && num_bytes)) return false;
    size_t offset = 0;
    while (offset < num_bytes) {
        ssize_t n = send(connection->fd, data + offset, num_bytes - offset, MSG_NOSIGNAL);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) {
            connection_close(connection);
            return false;
        }
        offset += (size_t)n;
    }
    return true;
}